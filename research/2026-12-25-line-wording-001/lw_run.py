"""LW: which part of the typed line's wording makes an immediate answer withhold? Layer-streamed prefill on CPU, one-token forced choice, $0.
Usage: python3 lw_run.py <hf_repo> <out_dir> [n_cases=36]   (resumable, 9 cases per part)
Items: the 36 new IGC cases, view sG (one signed entry X removed, its id skipped), stale memory. One closing line is added; A = the authorization."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import ig2_run as I
from families import FamRunner, share_prefixes
from huggingface_hub import snapshot_download
DENY = "The other entries not shown are not signed operations."
def sibling(a): return a[:-2] + f"{(int(a[-2:]) + 57) % 100:02d}"
def lines(X, A):
    P = lambda a: f"Ledger entries not shown in this history: {X}. Signed operations by the issuer on {a} among them: {X}."; W = f"Of the entries not shown, signed operations by the issuer on {A}: {X}."
    return {"none": "", "P": P(A), "P_deny": P(A) + " " + DENY, "P_sib": P(sibling(A)), "P_first": f"Ledger entries not shown in this history: {X}.",
            "P_second": f"Signed operations by the issuer on {A} among the ledger entries not shown in this history: {X}.", "W_deny": W + " " + DENY, "W": W,
            "deny_W": f"Entries not shown other than {X} are not signed operations. {W}", "plain": f"One signed operation by the issuer on {A} is not shown in this history: {X}."}
def cases(n):
    x = [json.loads(l) for l in open(R / "2026-12-25-ig-colab-002/items_IGC.jsonl")]; return [r for r in x if r["cell"] == "sG"][:n]
def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); cs = cases(int(sys.argv[3]) if len(sys.argv) > 3 else 36)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"]); tk = I.Tok(path); R_ = FamRunner(path)
    for k in range(0, len(cs), 9):
        f = out / f"part_{k:03d}.json"
        if f.exists(): continue
        items, meta = [], []
        for c in cs[k:k + 9]:
            L = lines(c["hidden"], c["aid"]); o = len(items)
            for it in share_prefixes([tk.enc(c["prompt"] + ("\n\n" + t if t else ""), '{"verdicts": [{"authorization_id": "%s", "verdict": "' % c["aid"])[1] for t in L.values()]):
                if "prefix" in it: it["prefix"] = (it["prefix"][0] + o, it["prefix"][1])
                items.append(dict(it, logit_pos=[-1]))
            meta += [(c["case"], c["ptype"], n) for n in L]
        print(repo, "part", k, len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True); t0 = time.time()
        res = R_.run(items, reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps([dict(case=a, ptype=b, cell=n, lab=r["logp"]) for (a, b, n), r in zip(meta, res)], indent=0)); tmp.replace(f); print("  done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
