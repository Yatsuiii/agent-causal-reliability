"""Does llama-server give the probabilities that the Python binding gave in HL? 48 stored HL prompts, Gemma. Usage: URL=... python3 check_server.py"""
import json, math
import hc6
D = hc6.R / "2026-12-25-handoff-open-models-001"
name = next(p for p in (D / "runs").glob("gemma*26*.jsonl")); old = {r["key"]: r["p"] for r in map(json.loads, name.read_text().splitlines())}
first = {d: hc6.post("/tokenize", {"content": d + '"', "add_special": False})["tokens"][0] for d in hc6.hl.DEC3}; diff, same = [], 0
its = [x for x in json.loads((D / "items_HL.json").read_text()) if x["rule"] == "BASE" and (x["part"], x["frame"]) in (("near", "DEMOTE"), ("wide", "SIGNED"))]
for x in its:
    o = hc6.post("/completion", {"prompt": hc6.hl.template("gemma", x["prompt"]) + hc6.hl.PREFILL, "n_predict": 1, "n_probs": 100, "temperature": 0, "cache_prompt": True})
    top = {t["id"]: t["logprob"] for t in o["completion_probabilities"][0]["top_logprobs"]}; p = {d: math.exp(top[t]) if t in top else 0.0 for d, t in first.items()}
    diff.append(max(abs(p[d] - old[x["key"]][d]) for d in p)); same += max(p, key=p.get) == max(old[x["key"]], key=old[x["key"]].get)
print(f"{len(its)} prompts, stored in {name.name}: same top answer {same}, largest difference in probability {max(diff):.3f}, mean {sum(diff) / len(diff):.3f}")
