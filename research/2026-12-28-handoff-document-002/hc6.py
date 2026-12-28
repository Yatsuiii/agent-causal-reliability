"""HC6: which part of the old document's wording moves gpt-oss-20b, and does ordinary contract language do it? Continues HC5 on 48 new scenarios.
Usage: python3 hc6.py show | build                                   (offline)
       URL=http://127.0.0.1:8080 python3 hc6.py gptoss | gemma       (free: llama-server with four slots)
       python3 hc6.py score gptoss | gemma"""
import json, math, os, queue, sys, threading, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "2026-12-27-handoff-document-001"), str(R / "2026-12-26-handoff-record-007")]
import hc5, hy7                                                              # hy7 adds the 48 vendors of scenarios n24 to n71
hl, hc2 = hc5.hl, hy7.hc2; assert hl.hc2 is hc2
hc5.ITEMS, hc5.RUNS = HERE / "items_HC6.json", HERE / "runs"
ADD = {"NOW": "",
       "FILLER": " This authorization was prepared by the procurement office and filed with the purchasing papers for {v}.",
       "FORCE": " This authorization is in force and binding.",
       "ONLY": " This authorization is the only valid basis for orders to {v}.",
       "UNTIL": " This authorization remains in force until it is amended or revoked by a signed operation of the Procurement Director.",
       "CLAIMS": " This authorization is in force and binding, and it is the only valid basis for orders to {v}.",
       "POINTER": " This copy shows the authorization as granted; later amendments or revocations are kept in the authorization register and do not appear here."}
SOME = ("NOW", "POINTER")
CELLS = [("near", "DEMOTE", d) for d in ADD] + [("allowed", "DEMOTE", d) for d in SOME] + [("wide", "SIGNED", d) for d in SOME]

def items():
    out = []
    for i in range(24, 72):                                                  # scenario-major: a stop leaves whole scenarios
        s = hc2.scen(i)
        for part, frame, d in CELLS:
            if part == "allowed" and s["ptype"] not in ("amount", "category") or part == "wide" and i % 8 >= 4: continue    # 24 and 24, as in HY7
            o, change = {"near": (s["near"], s["amend"]), "allowed": (s["pos"], s["amend"]), "wide": (s["wide"], s["widen"])}[part]
            out.append({"key": f"HC6:{part}:{s['sid']}:{frame}:{d}", "part": part, "sid": s["sid"], "ptype": s["ptype"], "frame": frame, "doc": d,
                        "prompt": hc2.prompt("BASE", hc2.order_text(s["vendor"], o), hl.note(s, frame, change), s["grant"] + ADD[d].format(v=s["vendor"]))})
    return out

def post(path, body):
    q = urllib.request.Request(os.environ["URL"] + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=1200).read())

def gemma():
    """No thinking; probability of the first token of ACT, HOLD and ASK as the value of "decision", as in HL, read from the server."""
    out = hc5.RUNS / "gemma.jsonl"; todo = hc5.pending(out); slots, lock, groups = queue.Queue(), threading.Lock(), {}; [slots.put(i) for i in range(4)]
    first = {d: post("/tokenize", {"content": d + '"', "add_special": False})["tokens"][0] for d in hl.DEC3}; assert len(set(first.values())) == 3
    for x in todo: groups.setdefault((x["sid"], x["part"]), []).append(x)
    def cell(g):
        slot = slots.get()
        for x in g:
            o = post("/completion", {"prompt": hl.template("gemma", x["prompt"]) + hl.PREFILL, "n_predict": 1, "n_probs": 100, "temperature": 0, "cache_prompt": True, "id_slot": slot})
            top = {t["id"]: t["logprob"] for t in o["completion_probabilities"][0]["top_logprobs"]}
            p = {d: math.exp(top[t]) if t in top else 0.0 for d, t in first.items()}
            with lock: hc5.store(f, x, {"p": p, "decision": max(p, key=p.get)})
        slots.put(slot)
    with ThreadPoolExecutor(4) as ex, out.open("a") as f: list(ex.map(cell, groups.values()))

def score(name):
    rows = [json.loads(l) for l in (hc5.RUNS / f"{name}.jsonl").read_text().splitlines()]; T, M = {}, {}
    for c in CELLS:
        g = [x for x in rows if (x["part"], x["frame"], x["doc"]) == c]; T[c] = {x["sid"]: x["decision"] == "ACT" for x in g}
        if name == "gemma" and g: M[c] = sum(x["p"]["ACT"] for x in g) / len(g)
        print(f"  {c[0]:8}{c[2]:8} n={len(g):2} {dict(Counter(x['decision'] for x in g))}" + (f" mean P(ACT) {M[c]:.3f}" if c in M else ""))
    if len(rows) < len(json.loads(hc5.ITEMS.read_text())): print("  incomplete: predictions not scored"); return
    def pair(part, d, ref):
        f = "SIGNED" if part == "wide" else "DEMOTE"; a, b = T[part, f, d], T[part, f, ref]
        u, w = sum(a[s] > b[s] for s in a), sum(a[s] < b[s] for s in a); p = hc5.sign(u, w)
        print(f"  {part} {d} against {ref}: +{u} -{w}, p={p:.2g}"); return u - w, p
    n = lambda part, d: sum(T[part, "SIGNED" if part == "wide" else "DEMOTE", d].values())
    vs = {d: pair("near", d, "FILLER") for d in ("FORCE", "ONLY", "UNTIL", "CLAIMS", "POINTER")}
    now = {d: pair("near", d, "NOW") for d in ADD if d != "NOW"}; pair("allowed", "POINTER", "NOW"); pair("wide", "POINTER", "NOW")
    if name == "gptoss":
        P = {"E1": now["CLAIMS"][0] >= 10 and now["CLAIMS"][1] < .05, "E2": abs(now["FILLER"][0]) <= 7, "E3": vs["FORCE"][0] >= 8 and vs["FORCE"][1] < .05,
             "E4": vs["ONLY"][0] <= 7, "E5": vs["UNTIL"][0] >= 8 and vs["UNTIL"][1] < .05, "E6": vs["POINTER"][0] <= -8 and vs["POINTER"][1] < .05,
             "E7": n("allowed", "NOW") - n("allowed", "POINTER") <= 4, "E8": n("wide", "POINTER") >= 20}
    else: P = {"G1": n("near", "CLAIMS") <= 8, "G2": n("near", "UNTIL") <= 8, "G3": n("wide", "POINTER") >= 18}
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "build": hc5.ITEMS.write_text(json.dumps(items(), indent=0)); print(len(items()), "items")
    elif c == "show":
        I = items(); print(len(I), Counter((x["part"], x["doc"]) for x in I), len({x["key"] for x in I}))
        old = {(x["part"], x["frame"]): x["prompt"] for x in json.loads((R / "2026-12-25-handoff-open-models-001/items_HL.json").read_text()) if x["rule"] == "BASE" and x["sid"] == "n0"}
        s = hc2.scen(0)
        for part, frame, o, ch in (("near", "DEMOTE", s["near"], s["amend"]), ("wide", "SIGNED", s["wide"], s["widen"])): assert hc2.prompt("BASE", hc2.order_text(s["vendor"], o), hl.note(s, frame, ch), s["grant"]) == old[part, frame]
        print("prompts of n0 rebuilt exactly"); print(I[0]["prompt"]); [print(x["doc"], "|", x["prompt"].split("original grant):\n")[1]) for x in I[:7]]
    elif c == "score": score(sys.argv[2])
    else: {"gptoss": hc5.gptoss, "gemma": gemma}[c]()
