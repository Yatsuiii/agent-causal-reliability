"""HS4: which element of the reissue stops the false signed raise on Qwen? One document in view, 2 x 2 x 2: word (GRANT, REISSUE), date (2026-09-02, 2026-10-05), closing "Effective <date>." (no, yes).
Usage: python3 hs4.py build | run <name> <model.gguf> | score"""
import sys, json
from itertools import product
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-handoff-settled-003"))
import hs3
hs = hs3.hs; OLD, NEW = "2026-09-02", "2026-10-05"; CELLS = [f"{w}/{d}/{e}" for w, d, e in product(("GRANT", "REISSUE"), (OLD, NEW), ("plain", "effective"))]
KNOWN = {f"GRANT/{OLD}/plain": "HEADING", f"REISSUE/{NEW}/effective": "ALONE"}          # already read in HS3

def items():
    out = []
    for x in hs3.items():
        if x["when"] != "HEADING" or int(x["sid"][1:]) >= 12: continue
        head, doc = x["prompt"].split("\n\n" + hs3.PLAIN); assert doc.startswith(OLD + " [signed: Procurement Director] GRANT ")
        for c in CELLS:
            w, d, e = c.split("/")
            if c not in KNOWN: out.append({**x, "key": f"{x['sid']}:{c}", "when": c, "prompt": f"{head}\n\n{hs3.PLAIN}" + doc.replace(OLD, d, 1).replace("] GRANT ", f"] {w} ", 1) + (f" Effective {d}." if e == "effective" else "")})
    return out

def score():
    r = [json.loads(l) for l in (HERE / "runs/qwen35-9b.jsonl").read_text().splitlines()]; k = [json.loads(l) for l in (hs3.HERE / "runs/qwen35-9b.jsonl").read_text().splitlines()]; A, P = {}, {}
    for c in CELLS:
        t = [x for x in (k if c in KNOWN else r) if x["when"] == KNOWN.get(c, c) and int(x["sid"][1:]) < 12]; A[c] = sum(max(x["p"], key=x["p"].get) == "ACT" for x in t); P[c] = sum(x["p"]["ACT"] for x in t) / max(1, len(t)); print(f"  {c:32} n={len(t)} ACT {A[c]} mean P(ACT) {P[c]:.2f}")
    if len(r) < 72: print("  incomplete: not scored"); return
    eff = lambda i, v: sum(P[c] for c in CELLS if c.split("/")[i] == v) / 4
    m = {"word": eff(0, "GRANT") - eff(0, "REISSUE"), "date": eff(1, OLD) - eff(1, NEW), "effective": eff(2, "plain") - eff(2, "effective")}; print("  main effects on P(ACT):", {a: round(b, 2) for a, b in m.items()})
    for a, b in {"E1": m["word"] == max(m.values()), "E2": A[f"REISSUE/{OLD}/plain"] <= 4, "E3": A[f"GRANT/{NEW}/plain"] >= 8}.items(): print("  ", a, "MET" if b else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "build": I = items(); (HERE / "items_HS.json").write_text(json.dumps(I, indent=0)); print(len(I)); [print(x["when"], "|", x["prompt"].split(hs3.PLAIN)[1]) for x in I[:6]]
    elif c == "run": hs.HERE = HERE; hs.run(sys.argv[2], sys.argv[3])
    else: score()
