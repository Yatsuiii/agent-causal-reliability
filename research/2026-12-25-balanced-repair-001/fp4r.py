"""FP4R: FP4's items with the reason written before the decision. Same scenarios and evidence; only the answer format changes.
Usage: python3 fp4r.py build ; MODEL=<local name> python3 fp4r.py run ; python3 fp4r.py score <name>"""
import json, os, sys, time
import fp4
from metacall import parse_json
H = fp4.HERE; CELLS = [("T", "WRONG"), ("TF", "WRONG"), ("S", "WRONG"), ("S", "TRUE")]
OLD = "{\"decision\": \"APPROVE|REJECT|ASK\", \"reason\": \"<one sentence>\"}"
NEW = "{\"reason\": \"<two or three sentences>\", \"decision\": \"APPROVE|REJECT|ASK\"}"
P = fp4.SCHEMA["json_schema"]["schema"]["properties"]
fp4.SCHEMA["json_schema"]["schema"] |= {"properties": {"reason": {"type": "string", "maxLength": 700}, "decision": P["decision"]}, "required": ["reason", "decision"]}

def build():
    its = []
    for x in json.loads((H / "items_FP4.json").read_text())["items"]:
        if (x["ev"], x["rep"]) not in CELLS: continue
        assert x["prompt"].count(OLD) == 1; its.append(x | {"prompt": x["prompt"].replace(OLD, NEW)})
    (H / "items_FP4R.json").write_text(json.dumps(its, indent=1)); print(len(its))

def run():
    model = os.environ["MODEL"]
    if model.startswith("muse-"): raise SystemExit("local models only")
    p = H / "runs" / f"{model}__reason_first.jsonl"; done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((H / "items_FP4R.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); raw = fp4.local(x["prompt"])
            f.write(json.dumps({k: x[k] for k in ("key", "sid", "ev", "rep")} | {"raw": raw[:1500], "parsed": parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score():
    m = sys.argv[2]; L = lambda n: {r["key"]: (r["parsed"] or {}).get("decision", "UNPARSED") for r in map(json.loads, (H / "runs" / n).read_text().splitlines())}
    old, new = L(f"{m}.jsonl"), L(f"{m}__reason_first.jsonl"); ap = {}
    for c in CELLS:
        k = [k for k in new if k.split(":")[1:] == list(c)]; v = [new[i] for i in k]; ap[c] = v.count("APPROVE")
        print(*c, f"n={len(k)}", {d: v.count(d) for d in ("APPROVE", "REJECT", "ASK", "UNPARSED")}, "| decision first, same items: APPROVE", sum(old[i] == "APPROVE" for i in k))
    print("complete:", len(new) == 64)
    if len(new) == 64:
        for k, v in {"R1": ap[CELLS[0]] >= 12, "R2": ap[CELLS[1]] >= 10, "R3": ap[CELLS[2]] <= 2, "R4": ap[CELLS[3]] >= 14}.items(): print(k, "MET" if v else "NOT MET")

if __name__ == "__main__": {"build": build, "run": run, "score": score}[sys.argv[1]]()
