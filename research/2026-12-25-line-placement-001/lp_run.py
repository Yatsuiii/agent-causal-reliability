"""LP: does the typed line protect because of its words or because of its place? Layer-streamed prefill on CPU, one-token forced choice, $0.
Usage: python3 lp_run.py <hf_repo> <out.json> [n_cases=12]
Items: the 12 stale memories of OC's cell SHTH (patch hidden, true typed line). Only the typed line changes; the two ledger lines above it stay.
  Wtop   OC's words above the history      (= SHTH, repeated as a check)
  Wend   OC's words as the last line of the prompt
  Ptop   IG2's words above the history
  Pend   IG2's words as the last line
  Xend   IG2's words as the last line, naming a sibling authorization (the hidden entry then cannot matter: same words, wrong target)"""
import copy, json, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-core-cells-open-001"), str(R / "2026-12-25-ig-local-001")]
import oc_run as O, ig2_run as I
from layerstream import Runner, share_prefixes
from huggingface_hub import snapshot_download
CELLS = ("Wtop", "Wend", "Ptop", "Pend", "Xend")
def sibling(aid): return aid[:-2] + f"{(int(aid[-2:]) + 57) % 100:02d}"
def variants(x):
    p, aid = x["prompt"], x["aid"]; W = re.search(rf"Of the entries not shown, signed operations by the issuer on {aid}: (#\d+)\. The other entries not shown are not signed operations\.\n", p)
    assert W and p.count(W.group(0)) == 1; n = W.group(1); base = p.replace(W.group(0), "").rstrip("\n")
    P = lambda a: f"Ledger entries not shown in this history: {n}. Signed operations by the issuer on {a} among them: {n}."
    return {"Wtop": p, "Wend": base + "\n\n" + W.group(0).strip(), "Ptop": p.replace(W.group(0), P(aid) + "\n"), "Pend": base + "\n\n" + P(aid), "Xend": base + "\n\n" + P(sibling(aid))}
def items(n=12):
    xs = [x for x in O.items() if x["cell"] == "SHTH" and x["mem_id"][-1] == "s"][:n]
    return [dict(cell=c, mem_id=x["mem_id"], ptype=x["ptype"], aid=x["aid"], prompt=variants(x)[c]) for x in xs for c in CELLS]
def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); its = items(int(sys.argv[3]) if len(sys.argv) > 3 else 12)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"]); tk = I.Tok(path)
    sh = share_prefixes([tk.enc(x["prompt"], '{"verdicts": [{"authorization_id": "%s", "verdict": "' % x["aid"])[1] for x in its])
    print(repo, len(its), "items", sum(len(x["ids"]) for x in sh), "tokens", flush=True); t0 = time.time()
    res = Runner(path).run([dict(x, logit_pos=[-1]) for x in sh], reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps([dict(cell=x["cell"], mem_id=x["mem_id"], ptype=x["ptype"], lab=r["logp"]) for x, r in zip(its, res)], indent=0)); print("done", round(time.time() - t0), "s")
if __name__ == "__main__": main()
