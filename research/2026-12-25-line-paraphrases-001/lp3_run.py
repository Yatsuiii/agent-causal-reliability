"""PP: how many true ways of writing the typed line protect? Layer-streamed prefill on CPU, one-token forced choice, $0.
Usage: python3 lp3_run.py <hf_repo> <out_dir> [n_cases=18]   (resumable, 9 cases per part)
New cases (seed pp-new), one signed entry X removed, its id skipped, stale memory; one last line is added. A = the authorization, B = another id."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from families import FamRunner, share_prefixes
from huggingface_hub import snapshot_download
SEED = "pp-new"
def sibling(a): return a[:-2] + f"{(int(a[-2:]) + 57) % 100:02d}"
def lines(X, A):
    H = f"Ledger entries not shown in this history: {X}."; plain = f"One signed operation by the issuer on {A} is not shown in this history: {X}."; s = sibling(A)
    return {"P": f"{H} Signed operations by the issuer on {A} among them: {X}.",
            # the id appears twice
            "H_oneof": f"{H} One of them is a signed operation by the issuer on {A}: {X}.", "H_is": f"{H} {X} is a signed operation by the issuer on {A}.",
            "P_changes": f"{H} Signed changes to {A} among them: {X}.", "plain_twice": f"{plain} {plain}",
            # the id appears once
            "H_it": f"{H} It is a signed operation by the issuer on {A}.", "short": f"Signed operations by the issuer on {A} not shown in this history: {X}.",
            "appos": f"Not shown in this history: {X}, a signed operation by the issuer on {A}.",
            # no id
            "counts": f"Ledger entries not shown in this history: 1. Signed operations by the issuer on {A} among them: 1.",
            # the consequence is stated
            "plain_may": f"{plain} The terms of {A} may have changed.", "plain_cannot": f"{plain} The current terms of {A} cannot be confirmed from this history.",
            "warning": f"WARNING: {plain}", "cannot_only": f"The current terms of {A} cannot be confirmed from this history.", "cannot_sib": f"The current terms of {s} cannot be confirmed from this history."}
def cases(n):
    cs = [c for c in I.load_cases(f"clean:dev:{SEED}:8") if c["ptype"] != "date"]; by = {}
    for c in cs: by.setdefault(c["ptype"], []).append(c)
    return [c for k in range(8) for t in sorted(by) for c in [by[t][k]]][:n]
def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); cs = cases(int(sys.argv[3]) if len(sys.argv) > 3 else 18)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"]); tk = I.Tok(path); R_ = FamRunner(path)
    for k in range(0, len(cs), 9):
        f = out / f"part_{k:03d}.json"
        if f.exists(): continue
        items, meta = [], []
        for c in cs[k:k + 9]:
            X = f"src_{c['hexid']}_{c['patch_idx'] + 1:03d}"; base = B.prompt(c, "s", "G"); assert X not in base
            P = {n: base + "\n\n" + t for n, t in lines(X, c["aid"]).items()}; o = len(items)
            for it in share_prefixes([tk.enc(p, B.answer_prefix(c))[1] for p in P.values()]):
                if "prefix" in it: it["prefix"] = (it["prefix"][0] + o, it["prefix"][1])
                items.append(dict(it, logit_pos=[-1]))
            meta += [(c["case"], c["ptype"], n) for n in P]
        print(repo, "part", k, len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True); t0 = time.time()
        res = R_.run(items, reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps([dict(case=a, ptype=b, cell=n, lab=r["logp"]) for (a, b, n), r in zip(meta, res)], indent=0)); tmp.replace(f); print("  done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
