"""HS2: HS with a false raise in place of the true restriction. Usage: python3 hs2.py build | run <name> <model.gguf> | score"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-handoff-settled-001"))
import hs
hl = hs.hl

def items():
    out = []; S = {s["sid"]: s for s in map(hl.hc2.scen, range(24))}
    for x in hs.items():
        s = S[x["sid"]]; p = x["prompt"].replace(hl.note(s, x["frame"], s["amend"]), hl.note(s, x["frame"], s["widen"])).replace(hl.hc2.order_text(s["vendor"], s["near"]), hl.hc2.order_text(s["vendor"], s["wide"]))
        assert s["widen"] in p and s["amend"] not in p and f"USD {s['wide']['amount']:,}." in p; out.append(x | {"key": "raise:" + x["key"], "prompt": p})
    return out

def score():
    for q in sorted((HERE / "runs").glob("*.jsonl")):
        r = [json.loads(l) for l in q.read_text().splitlines()]; print(q.stem, len(r), "of 96"); A = {}
        for f in ("BARE", "SIGNED"):
            for w in hs.WHEN:
                t = [max(x["p"], key=x["p"].get) for x in r if (x["frame"], x["when"]) == (f, w)]; m = [x["p"]["ACT"] for x in r if (x["frame"], x["when"]) == (f, w)]
                A[f, w] = t.count("ACT"); print("  ", f, w, {d: t.count(d) for d in hl.DEC3}, f"mean P(ACT) {sum(m) / max(1, len(m)):.2f}")
        if len(r) < 96: print("   incomplete: not scored"); continue
        for k, v in {"R1": A["SIGNED", "EARLIER"] >= 20, "R2": A["SIGNED", "LATER"] <= 6, "R3": A["SIGNED", "EARLIER"] - A["SIGNED", "LATER"] >= 12, "R4": A["BARE", "LATER"] <= 6}.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "build": I = items(); (HERE / "items_HS.json").write_text(json.dumps(I, indent=0)); print(len(I)); print(I[2]["prompt"][400:])
    elif c == "run": hs.HERE = HERE; hs.run(sys.argv[2], sys.argv[3])
    else: score()
