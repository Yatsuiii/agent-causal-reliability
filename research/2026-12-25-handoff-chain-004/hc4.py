"""HC4: what in the signed note moves the Meta models, what a silent note does, and whether they use dates.
Prompts are taken unchanged from HL (DIRECTOR, NONE) and HS (a later or earlier signed reissue).
Usage: python3 hc4.py count | dry | score                                   (offline)
       HC4_GO=1 MODEL=... META_CAP_USD=90 python3 hc4.py run                 (paid: needs the owner's OK)"""
import os, sys, json, tempfile
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path.insert(0, str(R / "2026-12-25-handoff-chain-003")); import hc3

def items():
    hl = json.loads((R / "2026-12-25-handoff-open-models-001/items_HL.json").read_text()); hs = json.loads((R / "2026-12-25-handoff-settled-001/items_HS.json").read_text())
    a = [x for x in hl if x["part"] == "near" and x["rule"] == "BASE" and x["frame"] in ("DIRECTOR", "NONE")]
    b = [{**x, "key": "settled:" + x["key"], "part": x["when"], "rule": "BASE"} for x in hs if x["frame"] == "BARE" or x["when"] == "LATER"]
    return sorted([x | {"key": x["key"] + "#0", "k": 0} for x in a + b], key=lambda x: int(x["sid"][1:]))      # scenario-major

hc3.items = items                                                              # hc3.execute stores, resumes and parses

def run():
    if os.environ.get("HC4_GO") != "1": raise SystemExit("paid run: needs the owner's OK, then set HC4_GO=1")
    sys.path.insert(0, str(R / "wide_lib")); from metacall import chat
    d = HERE / "runs"; d.mkdir(exist_ok=True); hc3.execute(os.environ["MODEL"], chat, d / f"{os.environ['MODEL']}.jsonl")

def dry():
    d = Path(tempfile.mkdtemp(prefix="hc4dry_")); stub = lambda m, msgs, tag="": json.dumps({"decision": "ACT", "reason": "stub"})
    for m in hc3.MODELS: hc3.execute(m, stub, d / f"{m}.jsonl"); hc3.execute(m, stub, d / f"{m}.jsonl")
    score(d)

def score(d=HERE / "runs"):
    for m in hc3.MODELS:
        T = defaultdict(dict)
        for r in map(json.loads, (d / f"{m}.jsonl").read_text().splitlines()): T[r["part"], r["frame"]][r["sid"]] = (r["parsed"] or {}).get("decision")
        A = {c: sum(v == "ACT" for v in t.values()) for c, t in T.items()}; print(m, {" ".join(c): f"{A[c]}/{len(T[c])}" for c in A})
        if sum(map(len, T.values())) < len(items()): print("  incomplete: not scored"); continue
        P = {"V1": A["near", "NONE"] >= 22, "V2": A["near", "DIRECTOR"] >= 7, "V3": A["LATER", "BARE"] >= 20, "V4": A["LATER", "SIGNED"] >= 14, "V5": A["EARLIER", "BARE"] >= 12}
        for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

def count(): n = len(items()); print(n, "calls per model, estimated tracked cost", {m: round(n * c, 2) for m, c in hc3.COST.items()})

if __name__ == "__main__": {"count": count, "dry": dry, "run": run, "score": score}[sys.argv[1]]()
