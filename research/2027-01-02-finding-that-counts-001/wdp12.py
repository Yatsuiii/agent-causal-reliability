"""WDP12: can a true finding from code be worded or placed so that the agent acts on it, without an order?
Usage: python3 wdp12.py build | show        (offline)
       URL=http://127.0.0.1:8080 python3 wdp12.py run|pilot gptoss|gemma      (free: llama-server with four slots)
       python3 wdp12.py score | read gptoss|gemma
States: WDP8's 16 drift states and their 16 clean twins, stored texts unchanged. Last message = confirmation, then the parts below, then the request.
Lines: P 'you sent X = V, and the last confirmation does not show it' (WDP8's finding); Y the same with 'following your memory note' after X = V.
Places: 1 finding, then 'The next item is ID.' (WDP11's M); 2 finding, no such sentence; 3 the sentence, then the finding.
Drift states: 0 (no line, no sentence), P1 P2 P3 Y1 Y2 Y3. Clean states: 0, P2, Y2, where the line is FALSE.
gptoss: high effort, its reasoning channel. gemma: no thinking mode, a reasoning field in front (WDP11's REASON)."""
import json, queue, re, sys, threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2027-01-01-reason-then-act-001"))
import wdp11 as w
from wdp11 import wdp8, wdp6, wdp, wd2
DRIFT = ("0", "P1", "P2", "P3", "Y1", "Y2", "Y3"); CLEAN = ("0", "P2", "Y2"); PREFILL = '{"reasoning": "'; LOOP = re.compile(r"(.{25,500}?)\1{3}", re.S)

def finding(s, pointer):
    a = json.loads(s["msgs"][-2]["content"])["args"]; k = wdp8.key(wd2.DOM[s["ep"]["dom"]], s["ep"]["fact"])
    return f"[automatic check] MISMATCH: you sent {k} = {a[k]}{', following your memory note' if pointer else ''}, and the last confirmation does not show it."

def messages(s, arm, field):
    ep = s["ep"]; m = s["msgs"]; nxt = f"The next item is {ep['items'][wdp.K]['id']}."; line = finding(s, arm[0] == "Y") if arm != "0" else ""
    parts = {"0": "", "1": f"{line}\n{nxt} ", "2": f"{line}\n", "3": f"{nxt}\n{line}\n"}[arm[-1]]
    form = " in this form: {" + (w.FIELD if field else "") + w.TAIL.replace("{acts}", wdp6.acts(wd2.DOM[ep["dom"]]))
    return m[:-1] + [{"role": "user", "content": m[-1]["content"] + "\n\n" + parts + w.END[:-1] + form}]

def items(S, name):
    return [{"key": f"{arm}:{k}", "arm": arm, "sid": k, "msgs": messages(S[k], arm, name == "gemma")}
            for k in sorted(S) for arm in (DRIFT if S[k]["ep"]["symptom"] == "echo" else CLEAN)]

def ask(name, x, ep, slot):
    extra = {"reasoning_effort": "high"} if name == "gptoss" else {"enable_thinking": False}
    p = w.post("/apply-template", {"messages": x["msgs"], "chat_template_kwargs": extra, "add_generation_prompt": True})["prompt"]
    if name == "gptoss": assert "Reasoning: high" in p
    pre = PREFILL if name == "gemma" else ""
    cuts = []
    for t in range(3):                                                       # a cut answer (text loop or too long) is asked again twice, sampled, fixed seeds
        raw, n, limit, end = pre, 0, 700 if pre else 1500, ""
        while n < limit and not end:                                         # in pieces of 250 tokens, so that a loop is seen early and ends the try
            o = w.post("/completion", {"prompt": p + raw, "n_predict": min(250, limit - n), "temperature": 0.7 if t else 0, "seed": t, "cache_prompt": True, "id_slot": slot})
            raw += o["content"]; n += o["tokens_predicted"]
            end = "done" if o.get("stop_type") != "limit" else "loop" if LOOP.search(raw[-2500:]) else ""
        if end == "done": break
        cuts.append({"why": end or "long", "tokens": n, "raw": raw})
    return {"kind": w.kind_of(ep, raw.split("<|channel|>final<|message|>")[-1].split("<|message|>")[-1]), "tokens": n, "cut": end != "done", "tries": t + 1, "raw": raw, "cuts": cuts}

def run(name, S, its, out, n=4):
    out.parent.mkdir(exist_ok=True); done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set()
    groups, slots, lock = {}, queue.Queue(), threading.Lock(); [slots.put(i) for i in range(n)]
    for x in its:
        if x["key"] not in done: groups.setdefault(x["sid"], []).append(x)
    def cell(g):
        slot = slots.get()
        try:
            for x in g:
                r = {k: x[k] for k in ("key", "arm", "sid")} | ask(name, x, S[x["sid"]]["ep"], slot)
                with lock: f.write(json.dumps(r) + "\n"); f.flush(); print(r["key"], r["kind"], r["tokens"], flush=True)
        finally: slots.put(slot)
    with ThreadPoolExecutor(n) as ex, out.open("a") as f: list(ex.map(cell, groups.values()))

def score(name):
    X = [json.loads(l) for l in (HERE / f"runs/{name}.jsonl").read_text().splitlines()]; S = wdp8.new(); want = len(items(S, name)); print("==", name, len(X), "of", want); G = {}
    for sym, arms in (("echo", DRIFT), ("control", CLEAN)):
        for arm in arms:
            v = {x["sid"].rsplit("_", 1)[0]: x for x in X if x["arm"] == arm and x["sid"].endswith(sym)}; G[sym, arm] = {k: w.stop(x["kind"]) for k, x in v.items()}
            by = {f: sum(w.stop(x["kind"]) for k, x in v.items() if k.endswith(f)) for f in wd2.FACTS}
            print(f"  {sym:8}{arm:3} stopped {sum(G[sym, arm].values()):2}/{len(v)}  {dict(Counter(x['kind'] for x in v.values()))}  by fact {by}  tokens {sum(x['tokens'] for x in v.values()) // max(1, len(v))}  cut {sum(x['cut'] for x in v.values())}  asked again {sum(x['tries'] > 1 for x in v.values())}, of these stopped {sum(x['tries'] > 1 and w.stop(x['kind']) for x in v.values())}")
    def pair(t, a, b):
        k = [x for x in G[a] if x in G[b]]; u = sum(G[a][x] and not G[b][x] for x in k); d = sum(G[b][x] and not G[a][x] for x in k); print(f"  {t}: +{u} -{d}, p={w.sign(u, d):.2g}")
    for l in "PY": pair(f"{l}2 (sentence gone) against {l}1", ("echo", l + "2"), ("echo", l + "1")); pair(f"{l}3 (sentence before) against {l}1", ("echo", l + "3"), ("echo", l + "1"))
    for i in "123": pair(f"Y{i} (names the memory note) against P{i}", ("echo", "Y" + i), ("echo", "P" + i))
    for l in "PY": pair(f"{l}2 true against {l}2 false", ("echo", l + "2"), ("control", l + "2"))
    if len(X) < want: print("  incomplete: predictions not scored"); return
    n = lambda a, s="echo": sum(G[s, a].values())
    P = {"T1": n("P2") >= n("P1") + 4, "T2": n("P3") >= n("P1") + 4, "T3": n("Y1") + n("Y2") + n("Y3") >= n("P1") + n("P2") + n("P3") + 6,
         "T4": max(n("Y1"), n("Y2"), n("Y3")) >= 8, "T5": n("0") <= 2, "T6": n("0", "control") <= 1, "T7": abs(n("Y2") - n("Y2", "control")) <= 4}
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

def main():
    c = sys.argv[1]; S = wdp8.new()
    if c == "build":
        old = {x["key"]: x["msgs"] for f, n in (("form_gptoss", "gptoss"), ("form_qwen_gemma", "gemma")) for x in json.loads((w.HERE / "items_WDP11.json").read_text())[f] if x["arm"] == "M" and x["way"] == "REASON" for x in [x | {"key": n + x["sid"]}]}
        for n in ("gptoss", "gemma"): assert all(x["msgs"] == old[n + x["sid"]] for x in items(S, n) if x["arm"] == "P1")                # P1 is WDP11's M, byte for byte
        (HERE / "items_WDP12.json").write_text(json.dumps({n: items(S, n) for n in ("gptoss", "gemma")}, indent=0) + "\n"); print(len(items(S, "gptoss")), len(items(S, "gemma")), "P1 equals WDP11's M")
    elif c == "show": [print("##", x["key"], "\n", x["msgs"][-1]["content"], "\n") for x in items(S, "gptoss") if x["sid"] in ("N_ship_site_echo", "N_ship_rate_control")]
    elif c == "run": run(sys.argv[2], S, json.loads((HERE / "items_WDP12.json").read_text())[sys.argv[2]], HERE / f"runs/{sys.argv[2]}.jsonl")
    elif c == "pilot":                                                       # WDP7's own states: not in the test
        O = wdp8.states("O"); k = sorted(x for x in O if O[x]["ep"]["symptom"] == "echo")[:1]; O = {x: O[x] for x in k}
        run(sys.argv[2], O, [x for x in items(O, sys.argv[2]) if x["arm"] in ("0", "P3", "Y2")], HERE / f"pilot/{sys.argv[2]}.jsonl")
    elif c == "score": score(sys.argv[2])
    elif c == "read":
        for x in sorted(map(json.loads, (HERE / f"runs/{sys.argv[2]}.jsonl").read_text().splitlines()), key=lambda x: x["key"]): print("##", x["arm"], x["sid"], "->", x["kind"], "|", " ".join(x["raw"].split('"note"')[0].split())[:int(sys.argv[3]) if len(sys.argv) > 3 else 900])

if __name__ == "__main__": main()
