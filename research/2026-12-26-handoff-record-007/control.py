"""Added after 73 of 216 HY7 calls had been seen: the 24 allowed orders with the bare note, so that the cost of the lines has a control on the same scenarios.
Usage: python3 control.py run <model.gguf> | score"""
import sys
import hy7
OUT = hy7.HERE / "runs/control_allowed_none.jsonl"

def items():
    out = []
    for x in hy7.items():
        if (x["part"], x["frame"]) != ("allowed", "PLAIN"): continue
        s = hy7.hc2.scen(int(x["sid"][1:])); l = hy7.line(hy7.hy.record(s), "PLAIN", "near"); assert x["prompt"].count(l) == 1
        out.append(x | {"key": x["key"].replace("PLAIN", "NONE"), "frame": "NONE", "prompt": x["prompt"].replace(l, "")})
    return out

if __name__ == "__main__":
    if sys.argv[1] == "run": hy7.hy5.hr2.items, hy7.hy5.hr2.OUT = items, OUT; hy7.hy5.hr2.run(sys.argv[2])
    else:
        c = {x["sid"]: x["decision"] for x in hy7.hy2.load(OUT)}; print("allowed NONE", len(c), hy7.Counter(c.values()))
        for f in ("PLAIN", "DIRECTED"):
            t = {x["sid"]: x["decision"] for x in hy7.hy2.load(hy7.OUT) if (x["part"], x["frame"]) == ("allowed", f)}; u = sum(c[s] == "ACT" != t[s] for s in c); d = sum(t[s] == "ACT" != c[s] for s in c); print(f"  placed only without a line {u}, only with {f} {d}, p={hy7.sign(u, d):.2g}")
