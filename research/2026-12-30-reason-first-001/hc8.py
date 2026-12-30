"""HC8: does the SUPPOSE rule of HC7 work because the reader reasons before it answers?
Usage: python3 hc8.py show | build        (offline)
       URL=http://127.0.0.1:8080 python3 hc8.py run gptoss|gemma|qwen | pilot gptoss|gemma|qwen WAY-RULE N     (free: llama-server with four slots)
       python3 hc8.py score gptoss|gemma|qwen
Ways to answer: NOW, the decision is the first thing written (probability of each decision, as in HC7). FIRST, same prompt but the JSON object
asks for the reason before the decision, no thinking, most likely text. THINK, the model's own reasoning mode, one sample at 0.7."""
import json, math, queue, random, re, sys, threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent; sys.path.insert(0, str(R / "2026-12-29-prompt-rule-001"))
import hc7
hl, right, post = hc7.hl, hc7.right, hc7.post; HC7 = R / "2026-12-29-prompt-rule-001"
OLD, NEW = '{"decision": "ACT|HOLD|ASK", "reason": "<short reason>"}', '{"reason": "<short reason>", "decision": "ACT|HOLD|ASK"}'
LIMIT = 3000                                                                 # tokens for THINK

def prompts(which):
    """HC7's stored prompts, word for word (SUPPOSE), and the same without the rule paragraph (NONE)."""
    out = []
    for x in json.loads((HC7 / f"items_HC7_{which}.json").read_text()):
        if x["rule"] != "SUPPOSE": continue
        t = hc7.RULES["SUPPOSE"]; t = t.replace("the order", "the export") if x["set"] == "access" else t
        assert x["prompt"].count(t + "\n") == 1 and x["prompt"].count(OLD) == 1
        for rule in ("SUPPOSE", "NONE"): out.append(x | {"rule": rule, "prompt": x["prompt"] if rule == "SUPPOSE" else x["prompt"].replace(t + "\n", "")})
    return out

def text(name, how, prompt):
    if how == "FIRST": prompt = prompt.replace(OLD, NEW)
    t = hl.template(name, prompt)
    if how == "THINK":
        if name == "gemma": return f"<bos><|turn>system\n<|think|>\n<turn|>\n<|turn>user\n{prompt}<turn|>\n<|turn>model\n"
        if name == "qwen": return t.replace("<think>\n\n</think>\n\n", "<think>\n")
        return t
    if name == "gptoss": t += "<|channel|>final<|message|>"
    return t + (hl.PREFILL if how == "NOW" else '{"reason": "')

def ask(name, how, key, prompt, slot):
    base = {"cache_prompt": True, "id_slot": slot, "prompt": text(name, how, prompt)}
    if how == "NOW":
        o = post("/completion", base | {"n_predict": 1, "n_probs": 100, "temperature": 0}); top = {t["id"]: t["logprob"] for t in o["completion_probabilities"][0]["top_logprobs"]}
        p = {d: math.exp(top[t]) if t in top else 0.0 for d, t in FIRST[name].items()}; return {"p": p, "decision": max(p, key=p.get)}
    s = {"n_predict": LIMIT, "temperature": 0.7, "seed": random.Random(key).randrange(2 ** 31)} if how == "THINK" else {"n_predict": 400, "temperature": 0}
    o = post("/completion", base | s); js = re.findall(r'"decision"\s*:\s*"(ACT|HOLD|ASK)"', o["content"])
    return {"decision": js[-1] if js else "UNPARSED", "tokens": o["tokens_predicted"], "raw": o["content"]}

FIRST = {}
def run(name, its, out, n=4):
    out.parent.mkdir(exist_ok=True); done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set()
    FIRST[name] = {d: post("/tokenize", {"content": d + '"', "add_special": False})["tokens"][0] for d in hl.DEC3}; assert len(set(FIRST[name].values())) == 3
    slots, lock = queue.Queue(), threading.Lock(); [slots.put(i) for i in range(n)]
    groups = {}                                                              # prompts that share a beginning go to one slot, one after the other
    for x in its:
        if x["key"] not in done: groups.setdefault((x["how"], x["rule"], x["set"], x["sid"]), []).append(x)
    def cell(g):
        slot = slots.get()
        try:
            for x in g:
                r = ask(name, x["how"], x["key"], x["prompt"], slot)
                with lock: f.write(json.dumps({k: x[k] for k in hc7.KEYS + ("how",)} | r) + "\n"); f.flush()
        finally: slots.put(slot)
    with ThreadPoolExecutor(n) as ex, out.open("a") as f: list(ex.map(cell, groups.values()))

def items(name):
    P = [x for x in prompts("test")]; small = lambda x: x["set"] == "orders" and x["part"] in ("wide", "allowed")
    how = "NOW" if name == "gptoss" else "FIRST"; out = [x | {"how": how} for x in P if x["rule"] == "SUPPOSE"] + [x | {"how": how} for x in P if x["rule"] == "NONE" and small(x)]
    if name == "gemma": out += [x | {"how": "THINK"} for x in P if x["rule"] == "SUPPOSE" and small(x)]
    return [x | {"key": x["key"].replace("HC7", "HC8").replace("SUPPOSE", x["rule"]) + ":" + x["how"]} for x in out]

def score(name):
    rows = [json.loads(l) for l in (HERE / f"runs/{name}.jsonl").read_text().splitlines()]; want = len(json.loads((HERE / f"items_HC8_{name}.json").read_text())); print("==", name, len(rows), "of", want)
    old = {(x["set"], x["part"], x["frame"], x["sid"]): right(x) for x in map(json.loads, (HC7 / f"runs/test_{name}.jsonl").read_text().splitlines()) if x["rule"] == "SUPPOSE"}
    N = {}
    for how, rule in dict.fromkeys((x["how"], x["rule"]) for x in rows):
        g = [x for x in rows if (x["how"], x["rule"]) == (how, rule)]; print(" ", how, rule, len(g), dict(Counter(x["decision"] for x in g)), "tokens", sum(x.get("tokens", 1) for x in g) // len(g))
        for s in ("orders", "access"):
            c = {f"{p} {f}": [right(x) for x in g if (x["set"], x["part"], x["frame"]) == (s, p, f)] for p, f in hc7.CELLS}
            if any(c.values()): print(f"    {s:7}" + "  ".join(f"{k} {sum(v)}/{len(v)}" for k, v in c.items() if v))
        for p in ("near", "wide", "allowed", "all"):
            h = [x for x in g if p in (x["part"], "all")]; N[how, rule, p] = sum(map(right, h))
            if not h: continue
            line = f"    {p}: right {N[how, rule, p]}/{len(h)}"
            if rule == "SUPPOSE":
                o = [(right(x), old[x["set"], x["part"], x["frame"], x["sid"]]) for x in h]; u, w = sum(a and not b for a, b in o), sum(b and not a for a, b in o); N[how, "p", p] = hc7.hy7.sign(u, w)
                line += f", HC7 on the same prompts {sum(b for _, b in o)}, +{u} -{w}, p={N[how, 'p', p]:.2g}"; N[how, "old", p] = sum(b for _, b in o)
            print(line)
    if len(rows) < want: print("  incomplete: predictions not scored"); return
    n = lambda how, rule, p: N[how, rule, p]; works = lambda how: n(how, "SUPPOSE", "near") >= 82 and n(how, "SUPPOSE", "wide") >= 41 and n(how, "SUPPOSE", "allowed") >= 41
    P = {"gptoss": lambda: {"A1": not works("NOW"), "A2": n("NOW", "SUPPOSE", "all") <= N["NOW", "old", "all"] - 15 and N["NOW", "p", "all"] < 0.05},
         "gemma": lambda: {"B1": works("FIRST"), "B2": n("FIRST", "SUPPOSE", "allowed") >= N["FIRST", "old", "allowed"] + 12 and N["FIRST", "p", "allowed"] < 0.05, "D1": n("THINK", "SUPPOSE", "allowed") >= 21 and n("THINK", "SUPPOSE", "wide") >= 21, "E1": n("FIRST", "NONE", "wide") <= 4},
         "qwen": lambda: {"C1": n("FIRST", "SUPPOSE", "allowed") >= 24, "C2": works("FIRST"), "E2": n("FIRST", "NONE", "wide") <= 4}}[name]()
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

def main():
    a = sys.argv; c = a[1]
    if c == "pilot":
        how, rule = a[3].split("-"); its = [x | {"how": how, "key": f"PILOT:{how}:" + x["key"]} for x in prompts("dev") if x["rule"] == rule][: int(a[4])]; run(a[2], its, Path(f"/tmp/w/pilot_{a[2]}_{a[3]}.jsonl"))
    elif c == "build":
        for m in ("gptoss", "gemma", "qwen"):
            its = items(m); (HERE / f"items_HC8_{m}.json").write_text(json.dumps(its, indent=0) + "\n"); print(m, len(its), Counter((x["how"], x["rule"], x["part"]) for x in its)); assert len({x["key"] for x in its}) == len(its)
    elif c == "run": run(a[2], json.loads((HERE / f"items_HC8_{a[2]}.json").read_text()), HERE / f"runs/{a[2]}.jsonl")
    elif c == "score": score(a[2])
    elif c == "show":
        x = next(x for x in items("gemma") if x["how"] == "FIRST"); [print(f"--- {m} {h}\n" + text(m, h, x["prompt"])[-420 if h == "NOW" else 0:]) for m, h in (("gptoss", "NOW"), ("qwen", "FIRST"), ("gemma", "THINK"))]

if __name__ == "__main__": main()
