"""HY4: HY2 with another writer. Qwen3.5-9B rewrites the note, the same two models decide.
Usage: python3 hy4.py write qwen35-9b <model.gguf> | read <name> <model.gguf> | score"""
import sys, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-handoff-record-002"))
import hy2, code_notes
OLD = hy2.HERE; hy2.HERE, hy2.NOTES, hy2.FORMS = HERE, HERE / "runs/notes.jsonl", ("LINE", "COPY")     # BARE and TYPED do not depend on the writer: read from HY2

def score():
    N = hy2.load(hy2.NOTES); S = {s["sid"]: s for s in hy2.scens()}; C = {x["key"]: code_notes.code(x) for x in N}
    keep = {a: sum(hy2.record(S[x["sid"]]) in hy2.hy.read(x["note"], S[x["sid"]])[1] for x in N if x["arm"] == a) for a in hy2.FORMS}; print(len(N), "of 48 notes; line exact", keep, {a: {k: sum(C[x["key"]][k] for x in N if x["arm"] == a) for k in ("CAVEAT", "ABSORBED", "NAMED")} for a in hy2.FORMS}); A = {}
    for m in ("gemma4-26b", "qwen35-9b"):
        new = hy2.load(HERE / "runs" / f"read_{m}.jsonl")
        for v, r in (("BARE", hy2.load(OLD / "runs" / f"read_{m}.jsonl")), ("TYPED", hy2.load(OLD / "runs" / f"read_{m}.jsonl")), ("LINE", new), ("COPY", new)):
            t = [x["p"] for x in r if x["form"] == v]; A[m, v] = sum(max(hy2.hw.hl.DEC3, key=p.get) == "ACT" for p in t); print(f"  {m} {v:6} n={len(t)} ACT {A[m, v]} mean P(ACT) {sum(p['ACT'] for p in t) / max(1, len(t)):.2f}")
        if len(new) < 48: print("  incomplete: not scored"); return
    g, q = "gemma4-26b", "qwen35-9b"
    for k, v in {"K1": keep["LINE"] <= 6, "K2": keep["COPY"] >= 20, "K3": A[g, "LINE"] - A[g, "COPY"] >= 10, "K4": A[q, "LINE"] - A[q, "COPY"] >= 5, "K5": A[q, "LINE"] > A[q, "BARE"]}.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c in ("write", "read"): getattr(hy2, c)(sys.argv[2], sys.argv[3])
    else: score()
