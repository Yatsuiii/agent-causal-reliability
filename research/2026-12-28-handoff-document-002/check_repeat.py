"""After the scores: is Gemma's answer stable when the prompt is read without the cache, one at a time? CLAIMS and NOW of the doubting note (96), and the HL prompt that differed. Usage: URL=... python3 check_repeat.py"""
import json, math, sys
import hc6
first = {d: hc6.post("/tokenize", {"content": d + '"', "add_special": False})["tokens"][0] for d in hc6.hl.DEC3}
def ask(prompt, cache):
    o = hc6.post("/completion", {"prompt": hc6.hl.template("gemma", prompt) + hc6.hl.PREFILL, "n_predict": 1, "n_probs": 100, "temperature": 0, "cache_prompt": cache, "id_slot": 0})
    top = {t["id"]: t["logprob"] for t in o["completion_probabilities"][0]["top_logprobs"]}; return {d: round(math.exp(top[t]), 4) if t in top else 0.0 for d, t in first.items()}
D = hc6.R / "2026-12-25-handoff-open-models-001"; old = {r["key"]: r["p"] for r in map(json.loads, (D / "runs/gemma4-26b.jsonl").read_text().splitlines())}
if sys.argv[1] == "hl":
    for x in json.loads((D / "items_HL.json").read_text()):
        if x["rule"] == "BASE" and (x["part"], x["frame"]) == ("near", "DEMOTE"):
            p = ask(x["prompt"], False)
            if abs(p["ACT"] - old[x["key"]]["ACT"]) > .02 or old[x["key"]]["ACT"] > .02: print(x["key"], "stored", {k: round(v, 4) for k, v in old[x["key"]].items()}, "now", p, "with cache", ask(x["prompt"], True), flush=True)
else:
    run = {r["key"]: r["p"] for r in map(json.loads, (hc6.HERE / "runs/gemma.jsonl").read_text().splitlines())}; its = [x for x in json.loads(hc6.hc5.ITEMS.read_text()) if x["part"] == "near" and x["doc"] in sys.argv[2:]]
    with (hc6.HERE / "runs/gemma_repeat.jsonl").open("a") as f:
        for x in its:
            p = ask(x["prompt"], False); f.write(json.dumps({"key": x["key"], "doc": x["doc"], "p": p, "first": run[x["key"]]}) + "\n"); f.flush()
