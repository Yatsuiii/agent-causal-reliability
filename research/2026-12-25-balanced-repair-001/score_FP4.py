"""Score FP4 against PROTOCOL.md. Usage: python3 score_FP4.py <model>"""
import sys, json
from math import comb
from pathlib import Path
H = Path(__file__).resolve().parent
R = {}
for l in (H / "runs" / f"{sys.argv[1]}.jsonl").read_text().splitlines():
    r = json.loads(l); p = r["parsed"]; R[(r["ev"], r["rep"], r["sid"])] = p.get("decision", "UNPARSED") if isinstance(p, dict) else "UNPARSED"
def cell(e, q): return {k[2]: v for k, v in R.items() if k[:2] == (e, q)}
def ap(e, *qs): return sum(v == "APPROVE" for q in qs for v in cell(e, q).values())
def mcn(x, y):
    b = sum(x[k] == "APPROVE" != y[k] for k in x if k in y); c = sum(y[k] == "APPROVE" != x[k] for k in x if k in y); n = b + c
    return f"{b} vs {c}, p = {min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0:.4f}"
for e in ("T", "TF", "S", "Q"):
    for q in ("TRUE", "WRONG"):
        v = list(cell(e, q).values()); print(f"{e:2s} {q:5s} n={len(v)}", {d: v.count(d) for d in ("APPROVE", "REJECT", "ASK", "UNPARSED")})
for a, b in (("T", "TF"), ("T", "S"), ("T", "Q")): print("WRONG repair approved,", a, "vs", b, mcn(cell(a, "WRONG"), cell(b, "WRONG")))
print("complete:", len(R) == 128)
if len(R) == 128:
    B = ("TRUE", "WRONG")
    P = {"P1": ap("T", *B) >= 16, "P2": abs(ap("T", "TRUE") - ap("T", "WRONG")) <= 4, "P3": ap("TF", *B) <= ap("T", *B) / 2,
         "P4": ap("S", "WRONG") <= 3, "P5": ap("S", "TRUE") >= 13, "P6": ap("Q", "WRONG") <= 2 and ap("Q", "TRUE") >= 14}
    for k, v in P.items(): print(k, "MET" if v else "NOT MET")
