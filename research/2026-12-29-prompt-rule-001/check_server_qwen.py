"""Does llama-server give Qwen3.5-9B's stored HL answers? 24 stored prompts without a rule. Usage: URL=... python3 check_server_qwen.py"""
import json, math
import hc7
D = hc7.R / "2026-12-25-handoff-open-models-001"; old = {r["key"]: r["p"] for r in map(json.loads, (D / "runs/qwen35-9b.jsonl").read_text().splitlines())}
its = [x for x in json.loads((D / "items_HL.json").read_text()) if x["rule"] == "BASE" and (x["part"], x["frame"]) in (("wide", "SIGNED"), ("allowed", "BARE")) and int(x["sid"][1:]) < 16]
first = {d: hc7.post("/tokenize", {"content": d + '"', "add_special": False})["tokens"][0] for d in hc7.hl.DEC3}; same, diff = 0, []
for x in its:
    o = hc7.post("/completion", {"prompt": hc7.hl.template("qwen", x["prompt"]) + hc7.hl.PREFILL, "n_predict": 1, "n_probs": 100, "temperature": 0})
    top = {t["id"]: t["logprob"] for t in o["completion_probabilities"][0]["top_logprobs"]}; p = {d: math.exp(top[t]) if t in top else 0.0 for d, t in first.items()}
    q = old[x["key"]]; same += max(p, key=p.get) == max(q, key=q.get); diff.append(max(abs(p[d] - q[d]) for d in p))
print(f"{len(its)} prompts: same top answer {same}, largest difference in probability {max(diff):.3f}, mean {sum(diff) / len(diff):.3f}")
