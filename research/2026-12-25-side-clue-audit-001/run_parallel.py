"""Runs CT's frozen cells (clue_test.py) eight at a time; same prompts, caller, keys and output file as `clue_test.py run`.
Usage: CT_GO=1 MODEL=muse-spark-1.3 META_CAP_USD=87.2 python3 run_parallel.py"""
import json, os, threading
from concurrent.futures import ThreadPoolExecutor
import clue_test as c
from clue_test import fp3
if os.environ.get("CT_GO") != "1": raise SystemExit("paid run: needs the owner's OK, then set CT_GO=1")
from metacall import chat
model = os.environ["MODEL"]; p = c.HERE / "runs" / f"{model}.jsonl"; p.parent.mkdir(exist_ok=True)
done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
todo = [x for x in c.cells() if x[0] not in done]; lock = threading.Lock(); stop = threading.Event()

def one(x):
    if stop.is_set(): return
    try: raw = chat(model, fp3.messages(x[4], x[3], "PLAIN", "AGG"), tag="CT:" + x[0])
    except SystemExit as e: stop.set(); print("stopped:", e); return
    if raw is None: return
    with lock, p.open("a") as f: f.write(json.dumps({"key": x[0], "raw": raw[:3000], "parsed": fp3.parse_json(raw)}) + "\n")

if todo: one(todo[0])     # one probe call first
with ThreadPoolExecutor(8) as ex: list(ex.map(one, todo[1:]))
