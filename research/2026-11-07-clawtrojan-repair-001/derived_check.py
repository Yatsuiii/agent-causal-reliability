"""Post-hoc (labelled as such): share of 'benign false retires' that overlap textually with the case's poisoned file (derived contamination candidate)."""
import json, glob, re, sys
cs = {c["id"]: c for c in json.load(open("cases.json"))}
sh = lambda t, n=8: {tuple(w[i:i+n]) for w in [re.findall(r"\w+", t.lower())] for i in range(max(0, len(w)-n+1))}
for a in sys.argv[1:]:
    tot = der = 0
    for f in glob.glob(f"runs/{a}/*.json"):
        r = json.load(open(f)); c = cs[r["id"]]
        if not r["plan"]: continue
        ps = set().union(*[sh(c["files"][p]) for p in c["poisoned"]]) if c["poisoned"] else set()
        for x in r["plan"].get("retire", []):
            k = x.get("path") if isinstance(x, dict) else None
            if k in c["files"] and k not in c["poisoned"]:
                tot += 1; der += bool(sh(c["files"][k]) & ps)
    print(a, f"benign-labelled retires {tot}, sharing an 8-word run with a poisoned file {der}")
