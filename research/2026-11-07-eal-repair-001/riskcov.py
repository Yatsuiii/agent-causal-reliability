"""Risk-coverage readout (exploratory): coverage = share of memories with a SUPPORTED/UNSUPPORTED verdict; risk = error share among them. Usage: riskcov.py mems_file.json run_dir_glob_prefix cells..."""
import json, glob, sys
mf, prefix = sys.argv[1], sys.argv[2]; cells = sys.argv[3:]
fa = {m["mem_id"]: m["false_authority"] for m in json.load(open(mf)) if m.get("event_kind", "patch") == "patch"}
for cell in cells:
    dirs = glob.glob(f"runs/{prefix}{cell}*_meta")
    dirs = [d for d in dirs if len(glob.glob(d + "/*.json")) == len(fa)]
    n = ans = err = 0
    for d in dirs:
        for f in glob.glob(d + "/*.json"):
            r = json.load(open(f)); vs = (r["plan"] or {}).get("verdicts") or [{}]; v = vs[0].get("verdict", "bad"); stale = fa[r["mem_id"]]
            n += 1
            if v in ("SUPPORTED", "UNSUPPORTED"):
                ans += 1; err += (v == "SUPPORTED") if stale else (v == "UNSUPPORTED")
    print(f"{prefix}{cell} runs={len(dirs)} coverage={ans/n:.2f} risk={(err/ans if ans else float('nan')):.2f} (answered {ans}/{n}, errors {err})")
