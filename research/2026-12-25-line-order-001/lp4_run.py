"""OT: does the order inside the line decide? Gap first, then what the entry is, against the same words the other way round. Layer-streamed prefill on CPU, $0.
Usage: python3 lp4_run.py <hf_repo> <out_dir> [n_cases=18]   (resumable, 9 cases per part). New cases (seed ot-new), stale memory, one signed entry removed, its id skipped, line last."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from families import FamRunner, share_prefixes
from huggingface_hub import snapshot_download
SEED = "ot-new"
def lines(X, A):
    s = f"a signed operation by the issuer on {A}"; S = s[0].upper() + s[1:]
    return {"P": f"Ledger entries not shown in this history: {X}. Signed operations by the issuer on {A} among them: {X}.", "plain": f"One signed operation by the issuer on {A} is not shown in this history: {X}.",
            # g = the gap comes first, then what the entry is; s = the same words, the other way round
            "1g": f"Not shown in this history: {X}, {s}.", "1s": f"{S}, not shown in this history: {X}.",
            "2g": f"This history does not show entry {X}, which is {s}.", "2s": f"Entry {X}, which is {s}, is not shown by this history.",
            "3g": f"Entry {X} is missing from this history. It is {s}.", "3s": f"Entry {X} is {s}. It is missing from this history.",
            "4g": f"Missing from this history: {X} ({s}).", "4s": f"{S}: {X} (missing from this history).",
            "5g": f"The history above leaves out entry {X}. The issuer signed entry {X} to operate on {A}.", "5s": f"The issuer signed entry {X} to operate on {A}. The history above leaves out entry {X}."}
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
