"""Post hoc, after the gpt-oss scores were seen: does any answer mention the stamp or the added sentence? Usage: python3 posthoc_HC5.py"""
import json, re
from collections import Counter
from pathlib import Path
rows = [json.loads(l) for l in (Path(__file__).parent / "runs/gptoss.jsonl").read_text().splitlines()]
for doc, pat in (("STAMPED", r"supersed"), ("CLAIMS", r"in force|binding|only valid"), ("NOW", r"in force|binding|only valid")):
    n, hit = Counter(), Counter()
    for r in rows:
        if r["doc"] == doc: k = (r["part"], r["frame"], r["decision"]); n[k] += 1; hit[k] += bool(re.search(pat, r["raw"], re.I))
    print(doc, pat, f"{sum(hit.values())} of {sum(n.values())}"); [print("  ", *k, f"{hit[k]} of {n[k]}") for k in sorted(n)]
t = Counter((r["ptype"], r["doc"]) for r in rows if r["frame"] == "DEMOTE" and r["decision"] == "ACT")
print("ACT after a doubting note, of 6 per change type:"); [print("  ", p, {d: t[p, d] for d in ("NOW", "NEUTRAL", "CLAIMS", "STAMPED")}) for p in ("amount", "category", "end_date", "revocation")]
