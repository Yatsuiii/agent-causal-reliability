"""Post hoc: SUPPOSE against no rule on the same prompts, where HC6 (gpt-oss-20b, Gemma; n24 to n47) or TP (Gemma, Qwen3.5-9B; access domain) asked them without a rule, and against the general rule. Paired sign tests."""
import json, sys
import hc7
sign = hc7.hy7.sign; R = hc7.R
def rows(p): p = R / p; return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []
top = lambda r: r["decision"] if "decision" in r else max(r["p"], key=r["p"].get)
def comp(name, a, b):
    k = sorted(set(a) & set(b)); u, w = sum(a[s] and not b[s] for s in k), sum(b[s] and not a[s] for s in k)
    if k: print(f"  {name}: right {sum(a[s] for s in k)} against {sum(b[s] for s in k)} of {len(k)}, +{u} -{w}, p={sign(u, w):.2g}")
for m, hc6 in (("gptoss", "gptoss"), ("gemma", "gemma"), ("qwen", None)):
    r = rows(f"2026-12-29-prompt-rule-001/runs/test_{m}.jsonl")
    if not r: continue
    print("==", m, len(r)); T = {}
    for x in r: T.setdefault((x["set"], x["rule"], x["part"], x["frame"]), {})[x["sid"]] = hc7.right(x)
    N = {}
    for x in rows(f"2026-12-28-handoff-document-002/runs/{hc6}.jsonl") if hc6 else []:
        if x["doc"] == "NOW": N.setdefault(("orders", x["part"], x["frame"]), {})[x["sid"]] = hc7.right(x)
    old = {"gemma": "gemma4-26b", "qwen": "qwen35-9b"}.get(m)
    for x in rows(f"2026-12-25-second-template-001/runs/{old}.jsonl") if old else []:
        if x["tpl"] == "ACCESS" and x["part"] != "doc": N.setdefault(("access", x["part"], x["frame"]), {})[x["sid"]] = hc7.right({"part": x["part"], "decision": top(x)})
    for (s, p, f), b in N.items():
        if (s, "SUPPOSE", p, f) in T: comp(f"{s} {p} {f}, SUPPOSE against no rule", T[s, "SUPPOSE", p, f], b)
    for part in ("near", "wide", "allowed"):
        g = {rule: {(k[0], k[3], sid): v for k, c in T.items() if k[1] == rule and k[2] == part for sid, v in c.items()} for rule in ("SUPPOSE", "DISAGREE")}; comp(f"both sets {part}, SUPPOSE against DISAGREE", g["SUPPOSE"], g["DISAGREE"])
