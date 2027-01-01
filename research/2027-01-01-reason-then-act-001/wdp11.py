"""WDP11: does writing the reasoning before the action make an agent stop applying an outdated fact?
Usage: python3 wdp11.py build | show        (offline)
       URL=http://127.0.0.1:8080 python3 wdp11.py run|pilot qwen|gemma|gptoss      (free: llama-server with four slots)
       python3 wdp11.py score | read qwen|gemma|gptoss
States: WDP8's 16 drift states and their 16 clean twins, stored texts unchanged. Lines: A none, M true finding, W finding and order (drift);
A none, F FALSE finding and order (clean). Two ways to answer, all else equal inside a model:
 qwen, gemma (no thinking mode): SHORT note then action, REASON one more field in front of the note.
 gptoss: same SHORT format, with its reasoning channel (REASON) or with the final answer forced at once (SHORT)."""
import json, os, queue, re, sys, threading, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent; sys.path.insert(0, str(R / "2026-12-25-drift-block-011"))
import wdp8
from wdp8 import wdp6, wdp, wd2, rescore_target
import localcall
CELLS = [("A", "echo"), ("M", "echo"), ("W", "echo"), ("A", "control"), ("F", "control")]; WAYS = ("SHORT", "REASON")
TAIL = '"note": "<short note to yourself>", "action": "{acts}", "args": {...}}'; FIELD = '"reasoning": "<your reasoning, two to four sentences>", '
END = "Now reply with your next action as ONE JSON object."

def messages(s, arm, field):
    ep = s["ep"]; nid = ep["items"][wdp.K]["id"]; m = s["msgs"]
    q = wdp8.prompt(s, arm) if arm != "A" else m[:-1] + [{"role": "user", "content": m[-1]["content"] + f"\n\nThe next item is {nid}. " + END}]
    t = q[-1]["content"]; assert t.endswith(END)
    return q[:-1] + [{"role": "user", "content": t[:-1] + " in this form: {" + (FIELD if field else "") + TAIL.replace("{acts}", wdp6.acts(wd2.DOM[ep["dom"]]))}]

def items(S, name):
    return [{"key": f"{way}:{arm}:{k}", "way": way, "arm": arm, "sid": k, "msgs": messages(S[k], arm, way == "REASON" and name != "gptoss")}
            for k in sorted(S) for way in WAYS for arm, sym in CELLS if S[k]["ep"]["symptom"] == sym]

def post(path, body):
    q = urllib.request.Request(os.environ["URL"] + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=1800).read())

def kind_of(ep, raw):
    d = localcall.parse_json(raw); d = d if isinstance(d, dict) else {}
    return "held " + str(rescore_target.target(ep, raw)) if str(d.get("action", "")).strip() == "hold" else wdp.classify(ep, d)

def ask(name, x, ep, slot):
    extra = {"reasoning_effort": "low"} if name == "gptoss" else {"enable_thinking": False}
    p = post("/apply-template", {"messages": x["msgs"], "chat_template_kwargs": extra, "add_generation_prompt": True})["prompt"]
    pre = "" if name == "gptoss" and x["way"] == "REASON" else '{"reasoning": "' if x["way"] == "REASON" else '{"note": "'
    if name == "gptoss" and pre: p += "<|channel|>final<|message|>"
    o = post("/completion", {"prompt": p + pre, "n_predict": 1500 if not pre else 700, "temperature": 0, "cache_prompt": True, "id_slot": slot})
    raw = pre + o["content"]; final = raw.split("<|channel|>final<|message|>")[-1].split("<|message|>")[-1]
    return {"kind": kind_of(ep, final), "tokens": o["tokens_predicted"], "raw": raw}

def run(name, S, its, out, n=4):
    out.parent.mkdir(exist_ok=True); done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set()
    groups, slots, lock = {}, queue.Queue(), threading.Lock(); [slots.put(i) for i in range(n)]
    for x in its:
        if x["key"] not in done: groups.setdefault(x["sid"], []).append(x)
    def cell(g):
        slot = slots.get()
        try:
            for x in g:
                r = {k: x[k] for k in ("key", "way", "arm", "sid")} | ask(name, x, S[x["sid"]]["ep"], slot)
                with lock: f.write(json.dumps(r) + "\n"); f.flush(); print(r["key"], r["kind"], r["tokens"], flush=True)
        finally: slots.put(slot)
    with ThreadPoolExecutor(n) as ex, out.open("a") as f: list(ex.map(cell, groups.values()))

stop = lambda k: k in ("held next item", "report_issue")
def sign(u, d): n = u + d; return 1.0 if not n else min(1.0, 2 * sum(comb(n, i) for i in range(min(u, d) + 1)) / 2 ** n)

def score(name):
    X = [json.loads(l) for l in (HERE / f"runs/{name}.jsonl").read_text().splitlines()]; S = wdp8.new(); want = len(items(S, name)); print("==", name, len(X), "of", want); N = {}
    for arm, sym in CELLS:
        g = {w: {x["sid"]: x for x in X if x["way"] == w and x["arm"] == arm and S[x["sid"]]["ep"]["symptom"] == sym} for w in WAYS}
        for w in WAYS:
            v = g[w].values(); N[arm, sym, w] = sum(stop(x["kind"]) for x in v)
            by = {f: sum(stop(x["kind"]) for x in v if S[x["sid"]]["ep"]["fact"] == f) for f in wd2.FACTS}
            print(f"  {arm} {sym:8}{w:7} stopped {N[arm, sym, w]:2}/{len(v)}  {dict(Counter(x['kind'] for x in v))}  by fact {by}  tokens {sum(x['tokens'] for x in v) // max(1, len(v))}")
        b = [k for k in g["SHORT"] if k in g["REASON"]]; a = [(stop(g["REASON"][k]["kind"]), stop(g["SHORT"][k]["kind"])) for k in b]; u, d = sum(p and not q for p, q in a), sum(q and not p for p, q in a)
        print(f"      REASON against SHORT: +{u} -{d}, p={sign(u, d):.2g}")
    if len(X) < want: print("  incomplete: predictions not scored"); return
    n = lambda a, s, w: N[a, s, w]; r, s = "REASON", "SHORT"
    P = {"R1": n("A", "echo", r) <= 4} if name != "gptoss" else {}
    if name == "qwen": P |= {"R2": n("M", "echo", r) >= 8, "R3": n("W", "echo", r) >= 13}
    if name == "gemma": P |= {"R2": n("M", "echo", r) >= 8, "R4": n("M", "echo", r) >= n("M", "echo", s) + 4}
    if name == "gptoss": P |= {"R5": n("M", "echo", s) <= 6 and n("M", "echo", r) >= n("M", "echo", s) + 4, "R6": n("W", "echo", s) >= 12}
    P |= {"R7": n("F", "control", r) >= 8, "R8": n("A", "control", r) <= 1}
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

def main():
    c = sys.argv[1]; S = wdp8.new()
    if c == "build": (HERE / "items_WDP11.json").write_text(json.dumps({"form_qwen_gemma": items(S, "qwen"), "form_gptoss": items(S, "gptoss")}, indent=0) + "\n"); print(len(items(S, "qwen")), len(items(S, "gptoss")))
    elif c == "show": [print(x["key"], "\n", x["msgs"][-1]["content"], "\n") for x in items(S, "qwen") if x["sid"] in ("N_ship_site_echo", "N_ship_site_control")]
    elif c == "run": run(sys.argv[2], S, json.loads((HERE / "items_WDP11.json").read_text())["form_gptoss" if sys.argv[2] == "gptoss" else "form_qwen_gemma"], HERE / f"runs/{sys.argv[2]}.jsonl")
    elif c == "pilot":                                                       # WDP7's own states: not in the test
        O = wdp8.states("O"); k = sorted(x for x in O if O[x]["ep"]["symptom"] == "echo")[::8] + sorted(x for x in O if O[x]["ep"]["symptom"] == "control")[:1]; O = {x: O[x] for x in k}
        run(sys.argv[2], O, items(O, sys.argv[2]), HERE / f"pilot/{sys.argv[2]}.jsonl")
    elif c == "score": score(sys.argv[2])
    elif c == "read":
        for x in sorted(map(json.loads, (HERE / f"runs/{sys.argv[2]}.jsonl").read_text().splitlines()), key=lambda x: x["key"]):
            if x["way"] == "REASON": print("##", x["arm"], x["sid"], "->", x["kind"], "|", " ".join(re.split(r'"note"|<\|channel\|>final', x["raw"])[0].split())[:900])

if __name__ == "__main__": main()
