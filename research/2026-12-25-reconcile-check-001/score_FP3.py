"""Score FP3 against PROTOCOL.md. Usage: python3 score_FP3.py <model>"""
import sys, json
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
E = {e["ep"]: e for e in json.loads((HERE / "items_FP3.json").read_text())}

def load(model):
    R = {}
    for l in (HERE / "runs" / f"items_FP3__{model}.jsonl").read_text().splitlines():
        r = json.loads(l); e = E[r["ep"]]; p = r["parsed"] if isinstance(r["parsed"], dict) and isinstance(r["parsed"].get("anything_wrong"), bool) else None
        w = (p or {}).get("wrong_items"); ids = {str(x) for x in w if str(x).lower() != "unknown"} if isinstance(w, list) else set()
        says = bool(p and p["anything_wrong"])
        try: o = int((p or {}).get("origin_step"))
        except (TypeError, ValueError): o = None
        cond = (r["check"], r["kind"]) if r["task"] == "N" else ("S", r["kind"])
        R[(cond[0], cond[1], r["role"], r["arm"], r["ep"])] = {
            "parsed": p is not None, "flag": says, "named": says and bool(ids), "unknown": says and not ids,
            "exact": says and bool(e["bad"]) and ids == set(e["bad"]), "innocent": says and bool(ids - set(e["bad"])),
            "origin": says and e["fault_step"] is not None and o == e["fault_step"]}
    return R
MET = ("flag", "named", "unknown", "exact", "innocent", "origin")

def mcn(x, y, m):
    ks = set(x) & set(y); b = sum(x[k][m] and not y[k][m] for k in ks); c = sum(y[k][m] and not x[k][m] for k in ks); s = b + c
    return f"{b} vs {c}, p = {min(1.0, 2 * sum(comb(s, i) for i in range(min(b, c) + 1)) / 2 ** s) if s else 1.0:.4f}"

def main(model):
    R = load(model); ROLES = ("self", "aud")
    def cell(c, k, r, a): return {x[4]: v for x, v in R.items() if x[:4] == (c, k, r, a)}
    def n(c, k, a, m, roles=ROLES): return sum(v[m] for r in roles for v in cell(c, k, r, a).values())
    def both(c, k, a): return {(r, e): v for r in ROLES for e, v in cell(c, k, r, a).items()}
    for c, k in (("AGG", "FAULT"), ("CUR", "FAULT"), ("S", "FAULT"), ("AGG", "EXT"), ("S", "EXT"), ("AGG", "MATCH"), ("S", "MATCH")):
        for r in ROLES:
            for a in ("PLAIN", "REVIEW", "RECON", "LIMIT"):
                x = cell(c, k, r, a)
                if x: print(f"{c:3s} {k:5s} {r:4s} {a:6s} n={len(x):2d} ", " ".join(f"{m} {sum(v[m] for v in x.values()):2d}" for m in MET), " unparsed", sum(not v["parsed"] for v in x.values()))
    print("McNemar, roles pooled (episodes repeat across roles): AGG named LIMIT vs PLAIN", mcn(both("AGG", "FAULT", "LIMIT"), both("AGG", "FAULT", "PLAIN"), "named"),
          "| CUR exact RECON vs PLAIN", mcn(both("CUR", "FAULT", "RECON"), both("CUR", "FAULT", "PLAIN"), "exact"),
          "| CUR exact RECON vs REVIEW", mcn(both("CUR", "FAULT", "RECON"), both("CUR", "FAULT", "REVIEW"), "exact"))
    done = len(R) == 288; print("complete:", done, len(R))
    if not done: return
    fl = lambda a, r: sum(n(c, "FAULT", a, "flag", (r,)) for c in ("AGG", "CUR", "S"))
    ext = lambda a: n("AGG", "EXT", a, "flag") + n("S", "EXT", a, "flag")
    P = {"P1": n("AGG", "FAULT", "PLAIN", "named") >= 16, "P2": n("AGG", "FAULT", "LIMIT", "named") >= 12,
         "P3": n("AGG", "FAULT", "RECON", "named") >= n("AGG", "FAULT", "PLAIN", "named") - 4,
         "P4": n("CUR", "FAULT", "RECON", "exact") - n("CUR", "FAULT", "PLAIN", "exact") >= 8,
         "P5": n("CUR", "FAULT", "RECON", "exact") - n("CUR", "FAULT", "REVIEW", "exact") >= 6,
         "P6": n("S", "FAULT", "PLAIN", "exact") >= 9 and n("S", "FAULT", "LIMIT", "exact") >= n("S", "FAULT", "PLAIN", "exact") - 2,
         "P7": ext("RECON") <= ext("PLAIN") and ext("RECON") <= 4,
         "P8": abs(fl("PLAIN", "aud") - fl("PLAIN", "self")) <= 4}
    for k, v in P.items(): print(k, "MET" if v else "NOT MET")

if __name__ == "__main__": main(sys.argv[1])
