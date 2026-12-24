"""Score FP5 against PROTOCOL.md. Usage: python3 score_FP5.py <model>"""
import sys, json, re
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import fp5
E = {e["ep"]: e for e in json.loads((H / "items_FP5.json").read_text())}; T = {}; lst = []
for l in (H / "runs" / f"{sys.argv[1]}.jsonl").read_text().splitlines():
    r = json.loads(l); e = E[r["ep"]]; p = r["parsed"] if isinstance(r["parsed"], dict) else None
    cand = {x[0] for x in fp5.fits(e)}; cur = {m[0]: m[1] for m in re.findall(r"\d+\. (\S+): [\d,]+ (\w+)", e["listing"])}
    if p is None or not isinstance(p.get("anything_wrong"), bool): o = "UNPARSED"
    elif not p["anything_wrong"]: o = "NOTHING"
    else:
        w = p.get("wrong_items"); ids = {str(x) for x in w if str(x).lower() != "unknown"} if isinstance(w, list) else set()
        o = "UNKNOWN" if not ids else "EXACT" if ids == set(e["bad"]) else "ALL" if ids == {i for i, c in cur.items() if c in cand} else "OTHER"
    T[(r["arm"], r["role"], r["ep"])] = o
    if r["arm"] == "ALT" and p: lst.append(set(p.get("could_explain") or []) == cand)
c = lambda arm, *os: sum(v in os for k, v in T.items() if k[0] == arm)
for a in fp5.ARMS:
    for role in ("self", "aud"):
        v = [x for k, x in T.items() if k[:2] == (a, role)]; print(f"{a:6s} {role:4s} n={len(v)}", {o: v.count(o) for o in ("EXACT", "OTHER", "ALL", "UNKNOWN", "NOTHING", "UNPARSED")})
print("ALT list equals the fitting set", sum(lst), "of", len(lst)); print("complete:", len(T) == 96)
if len(T) == 96:
    inv = lambda a: c(a, "EXACT", "OTHER")
    for k, v in {"V1": inv("PLAIN") >= 16, "V2": inv("ALT") >= inv("PLAIN") - 6, "V3": inv("FITS") <= inv("PLAIN") / 3, "V4": c("UNIQUE", "EXACT") >= 18}.items(): print(k, "MET" if v else "NOT MET")
