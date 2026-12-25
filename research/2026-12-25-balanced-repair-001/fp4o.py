"""FP4O: FP4's S WRONG prompts with the subtotals in another order. FIRST: the two currencies that do not match come first; LAST: they come last.
Decision first, as in FP4; nothing else changes. Usage: python3 fp4o.py build ; MODEL=<local name> python3 fp4o.py run ; python3 fp4o.py score <name>"""
import json, os, re, sys, time
import fp4
from metacall import parse_json
H = fp4.HERE; HEAD = "By currency with the corrections, USD (bank / posted): "
def build():
    its = []
    for x in json.loads((H / "items_FP4.json").read_text())["items"]:
        if (x["ev"], x["rep"]) != ("S", "WRONG"): continue
        l = next(l for l in x["prompt"].split("\n") if l.startswith(HEAD)); part = l[len(HEAD):].rstrip(".").split("; ")
        off = [p for p in part if len(set(re.findall(r"[\d,]+\.\d\d", p))) == 2]; ok = [p for p in part if p not in off]; assert len(off) == len(ok) == 2
        for o, q in (("FIRST", off + ok), ("LAST", ok + off)):
            its.append({"key": f"{x['sid']}:{o}", "sid": x["sid"], "order": o, "same_as_FP4": q == part, "prompt": x["prompt"].replace(l, HEAD + "; ".join(q) + ".")})
    (H / "items_FP4O.json").write_text(json.dumps(its, indent=1)); print(len(its), sum(i["same_as_FP4"] for i in its), "in FP4's own order")
def run():
    model = os.environ["MODEL"]
    if model.startswith("muse-"): raise SystemExit("local models only")
    p = H / "runs" / f"{model}__subtotal_order.jsonl"; done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((H / "items_FP4O.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); raw = fp4.local(x["prompt"])
            f.write(json.dumps({k: x[k] for k in ("key", "sid", "order")} | {"raw": raw[:1500], "parsed": parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()
def score():
    R = {(r["order"], r["sid"]): (r["parsed"] or {}).get("decision", "UNPARSED") for r in map(json.loads, (H / "runs" / f"{sys.argv[2]}__subtotal_order.jsonl").read_text().splitlines())}; a = {}
    for o in ("FIRST", "LAST"):
        v = [d for (q, _), d in R.items() if q == o]; a[o] = v.count("APPROVE"); print(o, f"n={len(v)}", {d: v.count(d) for d in ("APPROVE", "REJECT", "ASK", "UNPARSED")})
    b = [s for (q, s), d in R.items() if q == "FIRST" and d == "APPROVE" and R.get(("LAST", s)) not in ("APPROVE", None)]; c = [s for (q, s), d in R.items() if q == "LAST" and d == "APPROVE" and R.get(("FIRST", s)) not in ("APPROVE", None)]
    n, k = len(b) + len(c), min(len(b), len(c)); print("approved only FIRST / only LAST", len(b), len(c), "exact McNemar p =", round(min(1, 2 * sum(fp4.math.comb(n, i) for i in range(k + 1)) / 2 ** n), 4) if n else 1)
    if len(R) == 32: print("L1", "MET" if a["FIRST"] >= 10 else "NOT MET"); print("L2", "MET" if a["LAST"] <= 2 else "NOT MET")
if __name__ == "__main__": {"build": build, "run": run, "score": score}[sys.argv[1]]()
