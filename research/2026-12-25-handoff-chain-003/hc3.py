"""HC3: the provenance ladder and the asymmetric rule on the Meta models. Replaces HC2 (frozen, never run), which has no bare note.
Items are a subset of HL's (2026-12-25-handoff-open-models-001/items_HL.json), unchanged, so open and Meta models answer the same prompts.
Usage: python3 hc3.py count | dry                     (offline)
       HC3_GO=1 MODEL=... META_CAP_USD=90 python3 hc3.py run      (paid: needs the owner's OK)"""
import os, sys, json, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path.insert(0, str(R / "wide_lib"))
KEEP = {("near", f) for f in ("BARE", "SIGNED", "QUOTE", "DEMOTE")} | {("wide", "SIGNED"), ("allowed", "BARE")}
MODELS = ("muse-spark-1.3", "muse-ember-1.1")
COST = {"muse-spark-1.3": 0.0043, "muse-ember-1.1": 0.0005}          # tracked dollars per decision call, from the HC ledger rows

def items():
    its = json.loads((R / "2026-12-25-handoff-open-models-001" / "items_HL.json").read_text())
    its = [x for x in its if x["rule"] in ("BASE", "ASYM") and (x["part"], x["frame"]) in KEEP]
    two = lambda x: x["part"] == "near" and x["rule"] == "BASE"             # two samples where the wordings are compared (noise_HP.py: most variance is within prompt)
    return [x | {"key": f"{x['key']}#{k}", "k": k} for x in its for k in range(2 if two(x) else 1)]

def execute(model, chat, out):
    from metacall import parse_json
    done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set()
    todo = [x for x in items() if x["key"] not in done]
    with ThreadPoolExecutor(int(os.environ.get("WORKERS", "6"))) as ex, out.open("a") as f:
        for x, raw in ex.map(lambda x: (x, chat(model, [{"role": "user", "content": x["prompt"]}], tag="HC3:" + x["key"])), todo):
            if raw is None: continue                                   # failed call: not stored, a rerun retries it
            f.write(json.dumps({k: x[k] for k in ("key", "part", "sid", "ptype", "frame", "rule", "k")} | {"raw": raw[:1500], "parsed": parse_json(raw)}) + "\n"); f.flush()
    print(model, "stored", len(out.read_text().splitlines()), "of", len(items()))

def run():
    if os.environ.get("HC3_GO") != "1": raise SystemExit("paid run: needs the owner's OK, then set HC3_GO=1")
    from metacall import chat
    d = HERE / "runs"; d.mkdir(exist_ok=True); execute(os.environ["MODEL"], chat, d / f"{os.environ['MODEL']}.jsonl")

def dry():
    d = Path(tempfile.mkdtemp(prefix="hc3dry_"))
    stub = lambda m, msgs, tag="": json.dumps({"decision": "ASK" if "cannot widen an authorization" in msgs[0]["content"] else "ACT", "reason": "stub"})
    for m in MODELS: execute(m, stub, d / f"{m}.jsonl"); execute(m, stub, d / f"{m}.jsonl")
    print(d)

def count():
    n = len(items()); print(n, "calls per model, estimated tracked cost", {m: round(n * c, 2) for m, c in COST.items()})

if __name__ == "__main__": {"count": count, "dry": dry, "run": run}[sys.argv[1]]()
