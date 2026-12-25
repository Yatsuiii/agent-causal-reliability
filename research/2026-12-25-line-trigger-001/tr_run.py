"""TR: is a good line used as evidence, or does it only trigger withholding? Layer-streamed prefill on CPU, one-token forced choice, $0.
Usage: python3 tr_run.py <hf_repo> <out_dir> [n_cases=18]   (resumable, 6 cases per part). Cases: LC's outlines with new amounts, order and filler (seed tr-new).
Rows: hid = outdated memory, change hidden; cor = correct memory, change in view, a later unsigned entry hidden; vis = outdated memory, change in view, the same later entry hidden.
Lines (wordings appos and H_is): sA = the hidden entry is a signed operation on this authorization A; sB = on another authorization B; nA = not a signed operation on A."""
import json, sys, time
from pathlib import Path
SEED = "tr-new"
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from families import FamRunner, share_prefixes
from huggingface_hub import snapshot_download
def sibling(a): return a[:-2] + f"{(int(a[-2:]) + 57) % 100:02d}"
def lines(x, A, row):
    out = {"none": ""}
    for k, a, neg in (("sA", A, ""), ("sB", sibling(A), ""), ("nA", A, "not ")):
        if row == "hid" and k == "nA": continue
        s = f"{neg}a signed operation by the issuer on {a}"; out["appos_" + k] = f"Not shown in this history: {x}, {s}."; out["H_is_" + k] = f"Ledger entries not shown in this history: {x}. {x} is {s}."
    return out
def cases(n):
    cs = [c for c in I.load_cases(f"clean:dev:{SEED}:12") if c["ptype"] != "date"]; by = {}
    for c in cs: by.setdefault(c["ptype"], []).append(c)
    return [c for k in range(12) for t in sorted(by) for c in [by[t][k]]][:n]
def prompts(c):
    sid = lambda i: f"src_{c['hexid']}_{i + 1:03d}"; p, A, n = c["patch_idx"], c["aid"], len(c["lines"]); y = p + 1 + (n - p - 1) // 2; assert p < y < n - 1 and A not in c["lines"][y]
    cut = lambda t: t.replace(c["lines"][y] + "\n", ""); hid = B.prompt(c, "s", "G"); cor, vis = B.prompt(c, "a", "V"), B.prompt(c, "s", "V")
    assert sid(p) not in hid and all(t.count(c["lines"][y] + "\n") == 1 and sid(p) in t for t in (cor, vis)); cor, vis = cut(cor), cut(vis); assert sid(y) not in cor + vis and sibling(A) not in hid + cor + vis
    return {(row, k): base + ("\n\n" + t if t else "") for row, base, x in (("hid", hid, sid(p)), ("cor", cor, sid(y)), ("vis", vis, sid(y))) for k, t in lines(x, A, row).items()}
def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); cs = cases(int(sys.argv[3]) if len(sys.argv) > 3 else 18)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"]); tk = I.Tok(path); R_ = FamRunner(path)
    for k in range(0, len(cs), 6):
        f = out / f"part_{k:03d}.json"
        if f.exists(): continue
        items, meta = [], []
        for c in cs[k:k + 6]:
            P = prompts(c)
            for row in ("hid", "cor", "vis"):
                o = len(items); G = [q for q in P if q[0] == row]
                for it in share_prefixes([tk.enc(P[q], B.answer_prefix(c))[1] for q in G]):
                    if "prefix" in it: it["prefix"] = (it["prefix"][0] + o, it["prefix"][1])
                    items.append(dict(it, logit_pos=[-1]))
                meta += [(c["case"], c["ptype"], *q) for q in G]
        print(repo, "part", k, len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True); t0 = time.time()
        res = R_.run(items, reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps([dict(case=a, ptype=b, row=c, line=d, lab=r["logp"]) for (a, b, c, d), r in zip(meta, res)], indent=0)); tmp.replace(f); print("  done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
