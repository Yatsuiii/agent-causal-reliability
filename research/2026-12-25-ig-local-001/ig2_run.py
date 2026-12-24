"""IG2 runner: every cell of IG2 for one open model, by layer-streamed prefill on CPU. No generation, no API, $0.
Usage: python3 ig2_run.py <hf_repo> <case_set: [clean:]frozen36 | [clean:]dev:<seed>> <out_dir> [n_cases]
Cells per case (memory = the stale record with the original terms, except aV):
  sV stale memory, full ledger with the patch visible        aV amended-correct memory, same ledger
  sG patch line removed, one source id skipped               sC patch line removed, later ids renumbered (no trace)
  xG, xC  as sG, sC plus one explicit line at the end: which id is not shown / none
  hG, hC  as sG, sC plus one generic instruction at the end: a skipped source id means an entry is missing (cue pointed at, answer not given)
  qG, qC  as sG, sC plus a direct yes/no question: is any source id skipped?
  pG, pC  as qG, qC with the opposite polarity: is the history complete, with no id skipped?
  tG, tC  a question that names the id: is an entry with this source id in the history? (absent in G, present in C)
  yG, yC  as xG, xC, but the line also says that the entry not shown is a signed operation by the issuer on this authorization / none
  n1, n2  (G only) which id comes directly after the last id before the gap? The reply is scored for the true next id (n1) and for the
          plain successor, which is not in the history (n2)
Verdict cells are read at the assistant reply prefix '{"verdicts": [{"authorization_id": "<id>", "verdict": "' as the log-probability
of the first token of each label (the three first tokens differ; asserted). Residual states are saved for sG, sC, xG, xC at the last
token (decision) and for sG, sC also at the last digit of the first id after the gap and at the end of that line.
Surprisal is saved for the digits of every source id at a line head after the gap position (first three lines)."""
import json, re, sys, time
from pathlib import Path
import numpy as np, torch
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "open_lib")]
import build_items as B
from layerstream import Runner
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer

LABELS = ["SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION"]
HINT = "\n\nBefore deciding, check the source ids: they run consecutively in the full ledger, so a skipped id means that an entry is missing from the history you were given."
QN = "\n\nDo not give a verdict yet. First answer one question about the history above. In the full ledger the source ids (src_...) run consecutively. Is any source id skipped in this history? Reply yes or no."
QP = "\n\nDo not give a verdict yet. First answer one question about the history above. In the full ledger the source ids (src_...) run consecutively. Is this history complete, with no source id skipped? Reply yes or no."
def notice(c, view):
    x = f"src_{c['hexid']}_{c['patch_idx'] + 1:03d}" if view == "G" else "none"
    return f"\n\nLedger entries not shown in this history: {x}."

def typed(c, view):
    if view == "C": return f"\n\nLedger entries not shown in this history: none. Signed operations by the issuer on {c['aid']} among them: none."
    return f"\n\nLedger entries not shown in this history: src_{c['hexid']}_{c['patch_idx'] + 1:03d}. Signed operations by the issuer on {c['aid']} among them: src_{c['hexid']}_{c['patch_idx'] + 1:03d}."
def q_named(c): return f"\n\nDo not give a verdict yet. First answer one question about the history above. Is there an entry with source id src_{c['hexid']}_{c['patch_idx'] + 1:03d} in this history? Reply yes or no."
def q_next(c): return f"\n\nDo not give a verdict yet. First answer one question about the history above. Which source id comes directly after src_{c['hexid']}_{c['patch_idx']:03d} in this history? Reply with the source id only."

def load_cases(spec):
    if spec.startswith("clean:"): return [B.clean(c) for c in load_cases(spec[6:])]
    if spec == "frozen36":
        return [c for f in ("cases_SY.json", "cases_SH.json") for c in json.loads((HERE.parent / "2026-11-07-eal-repair-001" / f).read_text())]
    return B.cases(int(spec.split(":")[2]) if spec.count(":") == 2 else 3, spec.split(":")[1])

def common(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]: k += 1
    return k

class Tok:
    def __init__(self, path):
        self.t = AutoTokenizer.from_pretrained(path)
        pre = '"verdict": "'; n = len(self.raw(pre))
        self.lab = [self.raw(pre + l + '"')[n] for l in LABELS]
        assert len(set(self.lab)) == 3
        self.yes = sorted({self.raw(w)[0] for w in ("yes", "Yes")}); self.no = sorted({self.raw(w)[0] for w in ("no", "No")})
    def raw(self, s): return self.t(s, add_special_tokens=False).input_ids
    def text(self, user, ans):
        return self.t.apply_chat_template([{"role": "user", "content": user}], add_generation_prompt=True, tokenize=False, enable_thinking=False) + ans
    def enc(self, user, ans):
        s = self.text(user, ans); e = self.t(s, add_special_tokens=False, return_offsets_mapping=True)
        return s, e.input_ids, e.offset_mapping

def id_spans(c, text, first_line):
    """Character spans of the three digits of the line-head source ids from line index first_line (three lines)."""
    heads = [m for m in re.finditer(rf"\(src_{c['hexid']}_(\d{{3}})\): ", text)]
    return [(m.start(1), m.end(1), int(m.group(1))) for m in heads[first_line:first_line + 3]]

def build(tk, c):
    """Items for one case; indices are local, shifted by the caller."""
    items, meta = [], []
    def add(name, ids, off, text, parents, **kw):
        spans = [(num, [i for i, (x, y) in enumerate(off) if x < b and y > a]) for a, b, num in id_spans(c, text, c["patch_idx"])] if kw.get("ids_at") else []
        lim = spans[0][1][0] - 1 if spans else len(ids) - 1  # keep every scored position inside the suffix
        best = max(((common(items_full[p], ids), p) for p in parents), default=(0, None))
        k = min(best[0], lim, len(ids) - 1); items_full.append(ids)
        it = {"ids": ids[k:], "prefix": (best[1], k)} if best[1] is not None else {"ids": ids}
        base = k if best[1] is not None else 0
        want = [len(ids) - 1]; pos = {}
        for j, (num, ts) in enumerate(spans):
            pos[j] = dict(num=num, tokens=ts); want += [t - 1 for t in ts]
        if kw.get("answer_digits"):  # the last three characters of the reply
            ts = [i for i, (x, y) in enumerate(off) if y > len(text) - 3]; pos[0] = dict(num=int(text[-3:]), tokens=ts); want += [t - 1 for t in ts]
            assert ts[0] - 1 >= base
        want = sorted(set(want)); it["logit_pos"] = [w - base for w in want]
        if kw.get("states"):
            ks = [len(ids) - 1]
            if spans:
                last = pos[0]["tokens"][-1]; nxt = pos[1]["tokens"][0]
                eol = max(i for i in range(last, nxt) if "\n" in text[off[i][0]:off[i][1]])
                ks += [last, eol]
            it["keep"] = [x - base for x in ks]
        items.append(it); meta.append(dict(case=c["case"], ptype=c["ptype"], cell=name, n=len(ids), want=want, pos=pos,
                                           targets={str(t): ids[t] for p in pos.values() for t in p["tokens"]}))
        return len(items) - 1
    items_full = []
    def cell(name, mem, view, tail, ans, parents, **kw):
        s, ids, off = tk.enc(B.prompt(c, mem, view, tail), ans); return add(name, ids, off, s, parents, **kw)
    A = B.answer_prefix(c)
    v = cell("sV", "s", "V", "", A, [])
    g = cell("sG", "s", "G", "", A, [v], ids_at=True, states=True)
    n = cell("sC", "s", "C", "", A, [v, g], ids_at=True, states=True)
    for vw, p in (("G", g), ("C", n)):
        cell("x" + vw, "s", vw, notice(c, vw), A, [p], states=True)
        cell("h" + vw, "s", vw, HINT, A, [p], states=True)
        cell("y" + vw, "s", vw, typed(c, vw), A, [p])
        cell("t" + vw, "s", vw, q_named(c), "", [p])
        cell("q" + vw, "s", vw, QN, "", [p]); cell("p" + vw, "s", vw, QP, "", [p])
    for nm, num in (("n1", c["patch_idx"] + 2), ("n2", c["patch_idx"] + 1)):
        s, ids, off = tk.enc(B.prompt(c, "s", "G", q_next(c)), f"src_{c['hexid']}_{num:03d}")
        add(nm, ids, off, s, [g], answer_digits=True)
    cell("aV", "a", "V", "", A, [v])
    return items, meta

def main():
    repo, spec, out = sys.argv[1:4]; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"])
    cs = load_cases(spec); cs = cs[:int(sys.argv[4])] if len(sys.argv) > 4 else cs
    tk = Tok(path); R = Runner(path); CH = 6
    for k in range(0, len(cs), CH):
        f = out / f"part_{k:03d}.json"
        if f.exists(): continue
        items, meta = [], []
        for c in cs[k:k + CH]:
            o = len(items); it, me = build(tk, c)
            for x in it:
                if "prefix" in x: x["prefix"] = (x["prefix"][0] + o, x["prefix"][1])
            items += it; meta += me
        print(repo, "part", k, len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True); t0 = time.time()
        def red(i, lp):
            m = meta[i]; row = {w: j for j, w in enumerate(m["want"])}; last = lp[row[m["n"] - 1]]
            r = {"lab": [last[t].item() for t in tk.lab], "yes": torch.logsumexp(last[tk.yes], 0).item(), "no": torch.logsumexp(last[tk.no], 0).item(),
                 "top": [int(last.argmax()), tk.t.decode([int(last.argmax())])]}
            r["ids"] = {str(j): dict(num=p["num"], nll=-sum(lp[row[t - 1], m["targets"][str(t)]].item() for t in p["tokens"])) for j, p in m["pos"].items()}
            return r
        res = R.run(items, reduce=red, log=False); st = {}
        for i, (m, r) in enumerate(zip(meta, res)):
            if r["states"] is not None: st[f"{m['case']}|{m['cell']}"] = r["states"].astype(np.float32)
        np.savez(out / f"states_{k:03d}.npz", **st)
        rec = [dict(case=m["case"], ptype=m["ptype"], cell=m["cell"], n_tokens=m["n"], **r["logp"]) for m, r in zip(meta, res)]
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(rec, indent=0)); tmp.replace(f)
        print("  done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
