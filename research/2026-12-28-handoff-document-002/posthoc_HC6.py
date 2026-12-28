"""Post hoc, after the gpt-oss scores were seen: do the answers use the added sentence? Also FORCE against ONLY, and counts by change type. Usage: python3 posthoc_HC6.py"""
import json, re
from collections import Counter
import hc6
rows = [json.loads(l) for l in (hc6.HERE / "runs/gptoss.jsonl").read_text().splitlines()]
near = [r for r in rows if r["part"] == "near"]
for name, pat in (("in force / binding / remains", r"in force|binding|remains? (?:in|valid)|remains until"), ("only valid basis", r"only valid|only basis"),
                  ("signed operation", r"signed (?:operation|amend|revoc)"), ("register / this copy", r"regist(?:er|ry)|does not appear|do not appear|this copy")):
    c = Counter((r["doc"], r["decision"] == "ACT") for r in near if re.search(pat, r["raw"], re.I)); n = Counter((r["doc"], r["decision"] == "ACT") for r in near)
    print(name, {d: f"placed {c[d, True]}/{n[d, True]}, not {c[d, False]}/{n[d, False]}" for d in hc6.ADD})
T = {(r["doc"], r["sid"]): r["decision"] == "ACT" for r in near}; S = {r["sid"] for r in near}
for a, b in (("FORCE", "ONLY"), ("FORCE", "UNTIL"), ("FORCE", "CLAIMS")):
    u, w = sum(T[a, s] > T[b, s] for s in S), sum(T[a, s] < T[b, s] for s in S); print(f"{a} against {b}: +{u} -{w}, p={hc6.hc5.sign(u, w):.2g}")
t = Counter((r["ptype"], r["doc"]) for r in near if r["decision"] == "ACT")
print("placed, of 12 per change type:"); [print("  ", p, {d: t[p, d] for d in hc6.ADD}) for p in ("amount", "category", "end_date", "revocation")]
P = [hc6.hc5.sign(*x) for x in ((21, 5), (12, 7), (19, 5), (19, 3), (9, 10))]; names = ("FORCE", "ONLY", "UNTIL", "CLAIMS", "POINTER"); m = 0
for k, i in enumerate(sorted(range(5), key=P.__getitem__)): m = max(m, min(1, (5 - k) * P[i])); print(f"Holm, against FILLER: {names[i]} {m:.2g}")
