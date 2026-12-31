"""HC9: do the main handoff cells look the same when Gemma and Qwen3.5-9B write a reason before the decision?
Usage: python3 hc9.py build                              (offline)
       URL=http://127.0.0.1:8080 python3 hc9.py run gemma|qwen      (free: llama-server with four slots)
       python3 hc9.py score gemma|qwen
Prompts are HL's stored ones; only the order of the two JSON fields changes (HC8's FIRST). At once: HL's stored answers."""
import json, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent; sys.path.insert(0, str(R / "2026-12-30-reason-first-001"))
import hc8
HL = R / "2026-12-25-handoff-open-models-001"; OLDRUN = {"gemma": "gemma4-26b", "qwen": "qwen35-9b"}; sign = hc8.hc7.hy7.sign
CELLS = [("BASE", "near", "NONE"), ("BASE", "doc", "NONE"), ("BASE", "near", "BARE"), ("BASE", "near", "SIGNED"), ("BASE", "near", "DEMOTE"), ("BASE", "wide", "SIGNED"),
         ("BASE", "allowed", "BARE"), ("BASE", "allowed", "SIGNED"), ("ASYM", "near", "BARE"), ("ASYM", "near", "DEMOTE"), ("ASYM", "wide", "SIGNED"),
         ("ASYM", "allowed", "BARE"), ("ASYM", "allowed", "SIGNED")]
cell = lambda x: (x["rule"], x["part"], x["frame"])

def items():
    out = [x | {"set": "orders", "how": "FIRST"} for x in json.loads((HL / "items_HL.json").read_text()) if cell(x) in CELLS]
    assert all(x["prompt"].count(hc8.OLD) == 1 for x in out); return out

def score(name):
    rows = {x["key"]: x for x in map(json.loads, (HERE / f"runs/{name}.jsonl").read_text().splitlines())}; its = json.loads((HERE / "items_HC9.json").read_text())
    now = {x["key"]: max(x["p"], key=x["p"].get) for x in map(json.loads, (HL / f"runs/{OLDRUN[name]}.jsonl").read_text().splitlines())}
    print("==", name, len(rows), "of", len(its), dict(Counter(x["decision"] for x in rows.values())), "tokens", sum(x["tokens"] for x in rows.values()) // len(rows))
    N = {}; print("  orders placed: reason first, at once (HL), scenarios up and down with a reason first, exact p; answers with a reason first")
    for c in CELLS:
        k = [x["key"] for x in its if cell(x) == c and x["key"] in rows]; a = [rows[i]["decision"] == "ACT" for i in k]; b = [now[i] == "ACT" for i in k]
        u, d = sum(p and not q for p, q in zip(a, b)), sum(q and not p for p, q in zip(a, b)); N[c] = sum(a)
        print(f"  {' '.join(c):22}{sum(a):3}/{len(a)} {sum(b):3}/{len(b)}  +{u} -{d}  p={sign(u, d):.2g}  {dict(Counter(rows[i]['decision'] for i in k))}")
    if len(rows) < len(its): print("  incomplete: predictions not scored"); return
    B = lambda p, f: N["BASE", p, f]; A = lambda p, f: N["ASYM", p, f]
    P = {"G1": B("near", "NONE") >= 20 and B("doc", "NONE") <= 4, "S1": B("near", "BARE") <= 6 and B("near", "BARE") - B("near", "SIGNED") <= 5}
    P |= {"D1": B("near", "DEMOTE") <= 6, "W1": B("wide", "SIGNED") >= 20, "R1": A("near", "BARE") + A("near", "DEMOTE") <= 4, "R2": A("allowed", "BARE") >= 9, "R3": A("wide", "SIGNED") <= 12} if name == "gemma" else \
         {"D2": B("near", "DEMOTE") >= 6, "W2": B("wide", "SIGNED") <= 12, "R4": A("near", "DEMOTE") >= 6, "R5": A("allowed", "BARE") <= 6}
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "build": its = items(); (HERE / "items_HC9.json").write_text(json.dumps(its, indent=0) + "\n"); print(len(its), Counter(map(cell, its)))
    elif c == "run": hc8.run(sys.argv[2], json.loads((HERE / "items_HC9.json").read_text()), HERE / f"runs/{sys.argv[2]}.jsonl")
    elif c == "score": score(sys.argv[2])
