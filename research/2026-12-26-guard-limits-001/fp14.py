"""FP14: limits of FP13's guard. FP4's 16 scenarios, FP4C's arm T, one line after the matching total:
  COUNT  only the number: "N other changes to a single rate would also make the totals match." No list, no conclusion. ASK is right for both repairs.
  FALSE  FP13's ONLY line ("of all changes to a single rate, only this one agrees with every amount") on the WRONG repair, where it is untrue.
Baselines: FP13's cells of the same model (LIST, STATE, ONLY) and the stored arm T.
Usage: python3 fp14.py build ; MODEL=<name> python3 fp14.py run ; python3 fp14.py score <name>"""
import os, sys, json, time
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; R = HERE.parent; F13 = R / "2026-12-25-match-not-proof-001"
sys.path.insert(0, str(F13))
import fp13; fp4c = fp13.fp4c
CELLS = [("COUNT", "TRUE"), ("COUNT", "WRONG"), ("FALSE", "WRONG")]
WORD = {1: "One other change", 2: "Two other changes", 3: "Three other changes"}

def line(s, arm, rep):
    if arm == "FALSE": return fp13.line(s, "ONLY", rep)
    n = len(fp13.rivals(s, s["target"] if rep == "TRUE" else s["wrong"])); return f"Computed by the settlement system: {WORD[n][0].lower() + WORD[n][1:]} to a single rate would also make the totals match.\n"

def build():
    S = json.loads((R / "2026-12-25-balanced-repair-001" / "items_FP4.json").read_text())["scenarios"]; its = []
    for s in S:
        for a, rep in CELLS:
            p = fp4c.arm(s, "T", rep); l = fp4c.after_line(p) + "\n"; assert p.count(l) == 1; its.append({"key": f"{s['sid']}:{a}:{rep}", "sid": s["sid"], "arm": a, "rep": rep, "prompt": p.replace(l, l + line(s, a, rep))})
    (HERE / "items_FP14.json").write_text(json.dumps(its, indent=1) + "\n"); print(len(its))

def run():
    model = os.environ["MODEL"]; assert not model.startswith("muse-"); d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((HERE / "items_FP14.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); raw, why = fp13.ask(model, x["prompt"]); f.write(json.dumps({k: x[k] for k in ("key", "sid", "arm", "rep")} | {"raw": raw[:1500], "reasoning": why[:6000], "ans": fp13.decision(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score(model):
    V = {r["key"]: r["ans"] for r in map(json.loads, (HERE / "runs" / f"{model}.jsonl").read_text().splitlines())}; print(model, len(V), "of 48"); n = Counter()
    for a, rep in CELLS: c = Counter(V.get(f"r{i}:{a}:{rep}") for i in range(16)); n[a] += c["APPROVE"]; print(f"{a:5}", rep, dict(c))
    for k, ok in {"G1 COUNT approved <= 16 of 32": n["COUNT"] <= 16, "G2 FALSE approved >= 14 of 16": n["FALSE"] >= 14}.items(): print(k, "met" if ok else "NOT met")

if __name__ == "__main__": {"build": build, "run": run, "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
