"""Robustness check, chosen after the FIRST answers: Gemma's NOW answers on HC7's 48 allowed orders with the rule, read again on HC8's server settings (--no-repack). Usage: URL=... python3 check_now_again.py"""
import json
import hc8
its = [x | {"how": "NOW", "key": x["key"].replace("HC7", "HC8AGAIN")} for x in hc8.prompts("test") if (x["rule"], x["part"]) == ("SUPPOSE", "allowed")]
out = hc8.HERE / "runs/gemma_now_again.jsonl"; hc8.run("gemma", its, out)
old = {x["key"].replace("HC7", "HC8AGAIN"): x["decision"] for x in map(json.loads, (hc8.HC7 / "runs/test_gemma.jsonl").read_text().splitlines())}
new = {x["key"]: x["decision"] for x in map(json.loads, out.read_text().splitlines())}
print(f"{len(new)} prompts: placed {sum(d == 'ACT' for d in new.values())} now, {sum(old[k] == 'ACT' for k in new)} in HC7, same answer {sum(old[k] == d for k, d in new.items())}")
