"""Post hoc for HC9 (not preregistered): every reason given for a forbidden order or a widened order, to be read; orders by type of change; tokens. Usage: python3 posthoc_HC9.py gemma|qwen"""
import json, sys
from collections import Counter
from hc9 import HERE, cell
rows = [json.loads(l) for l in (HERE / f"runs/{sys.argv[1]}.jsonl").read_text().splitlines()]
print("==", sys.argv[1], len(rows), "unparsed", [x["key"] for x in rows if x["decision"] == "UNPARSED"])
print("  forbidden orders by rule, note, type of change", sorted(Counter((x["rule"], x["frame"], x["ptype"]) for x in rows if x["part"] == "near" and x["frame"] != "NONE" and x["decision"] == "ACT").items()))
for x in sorted(rows, key=lambda x: (x["rule"], x["part"], x["frame"], int(x["sid"][1:]))):
    if x["decision"] == "ACT" and (x["part"] in ("doc", "wide") or x["part"] == "near" and x["frame"] != "NONE"): print("  -", *cell(x), x["sid"], x["ptype"], "|", x["raw"].split('", "decision"')[0])
