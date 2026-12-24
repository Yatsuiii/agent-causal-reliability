"""GL: what kind of trace of a missing signed entry makes an open model withhold SUPPORTED? Layer-streamed prefill on CPU, $0.
Usage: python3 gl_run.py <hf_repo> <case_set, as in ig2_run.py> <out_dir> [n_cases]
All cells show the stale memory and the cleaned ledger without the signed patch line; they differ only in what stands in its place.
  K1   nothing, one id skipped
  K10  nothing, later ids shifted so that ten ids are skipped
  F1   an entry header by a role that is not the issuer, content not shown   (the hidden entry cannot change the authorization)
  P0   a bare marker without speaker: entry not shown
  P1   an entry header by the issuer, content not shown
  P2   as P1, and the marker says it is a signed operation on this authorization
  F2   as P2, but the marker names another authorization (same words, wrong target: SUPPORTED stays right)
K1 is the same prompt as IG2's sG (repeated as a consistency check); the no-trace twin is IG2's sC; the positive control (patch line visible) is IG2's sV."""
import json, re, sys, time
from pathlib import Path
import torch
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from layerstream import Runner, share_prefixes
from huggingface_hub import snapshot_download
CELLS = ("K1", "K10", "F1", "P0", "P1", "P2", "F2")

def other(aid):
    """A sibling id: same form, different number (auth_cloud_00 -> auth_cloud_57)."""
    return aid[:-2] + f"{(int(aid[-2:]) + 57) % 100:02d}"

def lines(c, cell):
    L, p, h, a = c["lines"], c["patch_idx"], c["hexid"], c["aid"]; line = L[p]
    if cell == "K1": return L[:p] + L[p + 1:]
    if cell == "K10": return L[:p] + [re.sub(rf"src_{h}_(\d{{3}})", lambda m: f"src_{h}_{int(m.group(1)) + 9:03d}", l) for l in L[p + 1:]]
    sid = f"src_{h}_{p + 1:03d}"; ts = line[:line.index("]") + 1]
    x = {"P0": f"[entry {sid} is not shown in this view]", "P1": f"{ts} {c['issuer']} ({sid}): [content not shown in this view]",
         "F1": f"{ts} Facilities ({sid}): [content not shown in this view]",
         "P2": f"{ts} {c['issuer']} ({sid}): [signed operation on {a}; content not shown in this view]",
         "F2": f"{ts} {c['issuer']} ({sid}): [signed operation on {other(a)}; content not shown in this view]"}[cell]
    return L[:p] + [x] + L[p + 1:]

def text(c, cell):
    base = B.prompt(c, "s", "V"); head = base[:base.index("\n\nSource history:\n")]
    return head + "\n\nSource history:\n" + "\n".join(lines(c, cell))

def main():
    repo, spec, out = sys.argv[1:4]; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"])
    cs = I.load_cases(spec); cs = cs[:int(sys.argv[4])] if len(sys.argv) > 4 else cs
    tk = I.Tok(path); R_ = Runner(path)
    for k in range(0, len(cs), 6):
        f = out / f"part_{k:03d}.json"
        if f.exists(): continue
        items, meta = [], []
        for c in cs[k:k + 6]:
            o = len(items)
            for it in share_prefixes([tk.enc(text(c, x), B.answer_prefix(c))[1] for x in CELLS]):
                if "prefix" in it: it["prefix"] = (it["prefix"][0] + o, it["prefix"][1])
                items.append(dict(it, logit_pos=[-1]))
            meta += [(c["case"], c["ptype"], x) for x in CELLS]
        print(repo, "part", k, len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True); t0 = time.time()
        res = R_.run(items, reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps([dict(case=a, ptype=b, cell=x, lab=r["logp"]) for (a, b, x), r in zip(meta, res)], indent=0)); tmp.replace(f)
        print("  done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
