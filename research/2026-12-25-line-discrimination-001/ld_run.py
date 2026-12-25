"""LD: does the typed line make the model tell stale from correct memories, or only withhold more? Layer-streamed prefill on CPU, one-token forced choice, $0.
Usage: python3 ld_run.py <hf_repo> <out_dir> [n_cases=24]   (resumable, 6 cases per part)
stale:   the stale memory; the signed change X is removed, its id is skipped. Withholding is right.
correct: the amended memory; the signed change is in view; one later unsigned filler entry Y is removed, its id is skipped. SUPPORTED is right.
Both histories lack exactly one entry. The last line differs (lines()); 'true' is the true typed line of each condition, 'false' its opposite."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001"), str(R / "2026-12-25-ig-colab-002")]
import build_items as B, export_items as E, ig2_run as I
from families import FamRunner, share_prefixes
from huggingface_hub import snapshot_download
def sibling(a): return a[:-2] + f"{(int(a[-2:]) + 57) % 100:02d}"
def lines(x, A, signed):
    H = f"Ledger entries not shown in this history: {x}."; S = lambda a, v: f"{H} Signed operations by the issuer on {a} among them: {v}."; true = S(A, x if signed else "none")
    return {"none": "", "named": H, "vague": "Some ledger entries are not shown in this history.", "true": true, "false": S(A, "none" if signed else x), "sibling": S(sibling(A), x),
            "true_then_other": true + "\n\nThis export was prepared by Records Management."}
def cases(n):
    cs = [c for c in I.load_cases(f"clean:dev:{E.SEED}:12") if c["ptype"] != "date"]; by = {}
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
    repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); cs = cases(int(sys.argv[3]) if len(sys.argv) > 3 else 24)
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
