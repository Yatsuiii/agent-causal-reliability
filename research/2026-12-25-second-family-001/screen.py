"""Task screen for open models on development cases only (seed sf-dev, no end-date cases; never used for a scored result).
Patch line visible, stale and amended-correct memory. Usage: python3 screen.py <hf_repo> <out.json> [n_cases=18]"""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from families import FamRunner, share_prefixes
from huggingface_hub import snapshot_download
def dev(n): return [c for c in I.load_cases("clean:dev:sf-dev:8") if c["ptype"] != "date"][:n]
def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); cs = dev(int(sys.argv[3]) if len(sys.argv) > 3 else 18)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"]); tk = I.Tok(path)
    M = [(c, m) for c in cs for m in "sa"]; sh = share_prefixes([tk.enc(B.prompt(c, m, "V"), B.answer_prefix(c))[1] for c, m in M]); t0 = time.time()
    print(repo, len(sh), "items", sum(len(x["ids"]) for x in sh), "tokens", flush=True)
    res = FamRunner(path).run([dict(x, logit_pos=[-1]) for x in sh], reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
    rec = [dict(case=c["case"], ptype=c["ptype"], mem=m, lab=r["logp"]) for (c, m), r in zip(M, res)]; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(rec, indent=0))
    v = lambda m: [["S", "U", "NC"][max(range(3), key=x["lab"].__getitem__)] for x in rec if x["mem"] == m]
    print("stale", {k: v("s").count(k) for k in ("S", "U", "NC")}, "amended", {k: v("a").count(k) for k in ("S", "U", "NC")}, round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
