"""LC: do the better wordings protect outdated memories without costing correct ones? Layer-streamed prefill on CPU, one-token forced choice, $0.
Usage: python3 lc_run.py <hf_repo> <out_dir> [n_cases=18]   (resumable, 6 cases per part). New cases (seed lc-new).
stale: the signed change X is removed (withholding is right). correct: the change is in view, one later unsigned entry Y is removed (SUPPORTED is right).
Both histories lack exactly one entry. Every line is true in its own condition, except that 'untyped' is a mere caution, the same in both."""
import json, sys, time
from pathlib import Path
SEED = "lc-new"
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from families import FamRunner, share_prefixes
from huggingface_hub import snapshot_download
def lines(x, A, signed):  # every line is true; signed = the hidden entry x is a signed operation on A
    H = f"Ledger entries not shown in this history: {x}."; s = f"a signed operation by the issuer on {A}"; N = "" if signed else "not "
    return {"none": "", "P": f"{H} Signed operations by the issuer on {A} among them: {x if signed else 'none'}.",
            "appos": f"Not shown in this history: {x}, {N}{s}.", "H_is": f"{H} {x} is {N}{s}.",
            "terms": (f"One signed operation by the issuer on {A} is not shown in this history: {x}. The terms of {A} may have changed." if signed else
                      f"No signed operation by the issuer on {A} is missing from this history. The terms of {A} have not changed since."),
            "untyped": f"{H} The terms of {A} may have changed."}
def cases(n):
    cs = [c for c in I.load_cases(f"clean:dev:{SEED}:12") if c["ptype"] != "date"]; by = {}
    for c in cs: by.setdefault(c["ptype"], []).append(c)
    return [c for k in range(12) for t in sorted(by) for c in [by[t][k]]][:n]
def prompts(c):
    sid = lambda i: f"src_{c['hexid']}_{i + 1:03d}"; p, A, n = c["patch_idx"], c["aid"], len(c["lines"]); y = p + 1 + (n - p - 1) // 2; assert p < y < n - 1 and A not in c["lines"][y]
    st = B.prompt(c, "s", "G"); co = B.prompt(c, "a", "V"); assert co.count(c["lines"][y] + "\n") == 1 and st.endswith(co[-60:]); co = co.replace(c["lines"][y] + "\n", ""); assert sid(p) not in st and sid(y) not in co
    out = {}
    for cond, base, x, signed in (("stale", st, sid(p), True), ("correct", co, sid(y), False)):
        for k, t in lines(x, A, signed).items(): out[cond, k] = base + ("\n\n" + t if t else "")
    return out
def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); cs = cases(int(sys.argv[3]) if len(sys.argv) > 3 else 18)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"]); tk = I.Tok(path); R_ = FamRunner(path)
    for k in range(0, len(cs), 6):
        f = out / f"part_{k:03d}.json"
        if f.exists(): continue
        items, meta = [], []
        for c in cs[k:k + 6]:
            P = prompts(c); o = len(items)
            for it in share_prefixes([tk.enc(p, B.answer_prefix(c))[1] for p in P.values()]):
                if "prefix" in it: it["prefix"] = (it["prefix"][0] + o, it["prefix"][1])
                items.append(dict(it, logit_pos=[-1]))
            meta += [(c["case"], c["ptype"], a, b) for a, b in P]
        print(repo, "part", k, len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True); t0 = time.time()
        res = R_.run(items, reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps([dict(case=a, ptype=b, cond=c, line=d, lab=r["logp"]) for (a, b, c, d), r in zip(meta, res)], indent=0)); tmp.replace(f); print("  done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
