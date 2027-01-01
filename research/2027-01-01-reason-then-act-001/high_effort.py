"""Exploratory, added after gpt-oss-20b's frozen run was scored: its low-effort reasoning is only about 30 tokens long. The same prompts (arms A and M,
drift states, reasoning on) at high effort. Not preregistered. Usage: URL=... python3 high_effort.py"""
import json, queue
from concurrent.futures import ThreadPoolExecutor
import wdp11 as w
S = w.wdp8.new(); out = w.HERE / "runs/gptoss_high.jsonl"; done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set()
its = sorted((x for x in w.items(S, "gptoss") if x["way"] == "REASON" and x["arm"] in "AM" and S[x["sid"]]["ep"]["symptom"] == "echo" and x["key"] not in done), key=lambda x: x["arm"] == "M")
slots = queue.Queue(); [slots.put(i) for i in range(4)]
def one(x):
    s = slots.get()
    try:
        p = w.post("/apply-template", {"messages": x["msgs"], "chat_template_kwargs": {"reasoning_effort": "high"}, "add_generation_prompt": True})["prompt"]; assert "Reasoning: high" in p
        o = w.post("/completion", {"prompt": p, "n_predict": 2500, "temperature": 0, "cache_prompt": True, "id_slot": s}); raw = o["content"]
        r = {k: x[k] for k in ("key", "way", "arm", "sid")} | {"kind": w.kind_of(S[x["sid"]]["ep"], raw.split("<|channel|>final<|message|>")[-1]), "tokens": o["tokens_predicted"], "raw": raw}
        with out.open("a") as f: f.write(json.dumps(r) + "\n")
        print(r["key"], r["kind"], r["tokens"], flush=True)
    finally: slots.put(s)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, its))
