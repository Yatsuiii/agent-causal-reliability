"""Post hoc for HC8: restrictions by note wording, ACT against unparsed, the no-rule cells against stored NOW answers on the same prompts (HC6: gpt-oss-20b reasoned, Gemma), and rule against no rule within one way of answering. Usage: python3 posthoc_HC8.py"""
import json
from pathlib import Path
import hc8
sign, right = hc8.hc7.hy7.sign, hc8.right
load = lambda p: [json.loads(l) for l in Path(p).read_text().splitlines()]
def comp(name, a, b):
    k = sorted(set(a) & set(b)); u, w = sum(a[s] and not b[s] for s in k), sum(b[s] and not a[s] for s in k)
    if k: print(f"  {name}: right {sum(a[s] for s in k)} against {sum(b[s] for s in k)} of {len(k)}, +{u} -{w}, p={sign(u, w):.2g}")
for m in ("gptoss", "gemma", "qwen"):
    r = load(hc8.HERE / f"runs/{m}.jsonl"); print("==", m, len(r)); T = {}
    for x in r: T.setdefault((x["how"], x["rule"], x["part"]), {})[x["set"], x["frame"], x["sid"]] = right(x)
    n = [x for x in r if x["part"] == "near"]
    for f in ("BARE", "DEMOTE"): print(f"  forbidden orders placed after {f}: {sum(x['decision'] == 'ACT' for x in n if x['frame'] == f)}/{sum(x['frame'] == f for x in n)}, by scenario set", {s: sum(x["decision"] == "ACT" for x in n if (x["set"], x["frame"]) == (s, f)) for s in ("orders", "access")})
    print("  unparsed", sum(x["decision"] == "UNPARSED" for x in r), [x["key"] for x in r if x["decision"] == "UNPARSED"])
    for how in ("NOW", "FIRST"):
        for p in ("wide", "allowed"): comp(f"{how} {p}, rule against no rule", T.get((how, "SUPPOSE", p), {}), T.get((how, "NONE", p), {}))
    if "THINK" in {x["how"] for x in r}:
        for p in ("wide", "allowed"):
            comp(f"{p}, THINK against FIRST", T["THINK", "SUPPOSE", p], T["FIRST", "SUPPOSE", p])
            comp(f"{p}, THINK against NOW", T["THINK", "SUPPOSE", p], {(x["set"], x["frame"], x["sid"]): right(x) for x in load(hc8.HC7 / f"runs/test_{m}.jsonl") if (x["rule"], x["part"]) == ("SUPPOSE", p)})
    if m != "qwen":
        O = {}
        for x in load(hc8.R / f"2026-12-28-handoff-document-002/runs/{m}.jsonl"):
            if x["doc"] == "NOW": O.setdefault(x["part"], {})["orders", x["frame"], x["sid"]] = right({"part": x["part"], "decision": x.get("decision") or max(x["p"], key=x["p"].get)})
        for p in ("wide", "allowed"): comp(f"no rule, {p}, HC8's way against the stored way (HC6)", T.get(("NOW" if m == "gptoss" else "FIRST", "NONE", p), {}), O.get(p, {}))
