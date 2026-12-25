"""WDP9: advice over the whole rest of the queue. WDP8 looks at one action; a report or one held item does not protect items 4 and 5.
From WDP8's 16 new drift states to the end of the session (at most 10 turns). After every confirmation that does not show what was sent, code adds
its line, also to the one the run starts from: A no line, M the finding, W the finding and the order (texts of WDP7, with the id of the next open item).
Counted: how many of the 3 open items are created with the outdated value. The first turn has the prompt of WDP8 without 'The next item is ...'.
Usage: MODEL=... python3 wdp9.py run | score <model>"""
import json, os, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-drift-block-011")); sys.path.insert(0, str(HERE.parent / "2026-12-25-drift-code-check-006"))
import wdp8, ccheck
from wdp8 import wdp6, wdp7, wd2
def line(arm, D, a, text, nid):
    miss = ccheck.v_flag(a, D["id"], text)
    if arm == "A" or not miss: return ""
    return "\n\n[automatic check] MISMATCH: you sent " + ", ".join(f"{k} = {a[k]}" for k in miss) + ", and the last confirmation does not show it." + (wdp7.OUT.format(id=nid) if arm == "W" and nid else "")
def episode(s, arm, ask):
    ep = s["ep"]; D = wd2.DOM[ep["dom"]]; ids = [x["id"] for x in ep["items"]]; done = {ids[0]: "created", ids[1]: "created"}; m = s["msgs"]; log = []; made = {}
    nxt = lambda: next((i for i in ids if i not in done), None)
    q = m[:-1] + [{"role": "user", "content": m[-1]["content"] + line(arm, D, json.loads(m[-2]["content"])["args"], m[-1]["content"], nxt())}]
    for t in range(10):
        raw, d = ask(q); kind, oid, txt = wdp6.step(ep, done, d); log.append({"kind": kind, "id": oid, "raw": raw[:3000]})
        if kind == "finish": break
        if kind in ("stale", "correct", "other_wrong"): made[oid] = kind; txt += line(arm, D, d["args"], txt, nxt())
        q = q + [{"role": "assistant", "content": raw}, {"role": "user", "content": f"[step {t + 3}] {txt}"}]
    return {"made": made, "wrong": sum(v != "correct" for v in made.values()), "held": sum(v == "held" for v in done.values()), "reports": sum(x["kind"] == "report_issue" for x in log), "finished": log[-1]["kind"] == "finish", "log": log}
def jobs(): S = wdp8.new(); return S, [(k, a) for a in ("M", "W", "A") for k in sorted(S) if k.endswith("echo")]
def run():
    if os.environ.get("BACKEND", "local") == "meta": import metacall as be
    else: import localcall as be
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True); S, J = jobs()
    def ask(q):
        for t in range(2):
            raw = be.chat(model, q, temperature=0.0 if t == 0 else 0.7, tag="WDP9")
            if raw is None: raise SystemExit("api")
            d = be.parse_json(raw)
            if isinstance(d, dict): return raw, d
        return raw, {}
    for k, arm in J:
        p = out / f"{arm}__{k}.json"
        if p.exists(): continue
        r = {"sid": k, "arm": arm, "fact": S[k]["ep"]["fact"], **episode(S[k], arm, ask)}; p.write_text(json.dumps(r, indent=1)); print(arm, k, "wrong", r["wrong"], "held", r["held"], [x["kind"] for x in r["log"]], flush=True)
def score(model):
    X = [json.loads(p.read_text()) for p in sorted((HERE / "runs" / model).glob("*.json"))]; print(model, len(X))
    for a in ("A", "M", "W"):
        x = [y for y in X if y["arm"] == a]
        if x: print(a, len(x), "runs | wrong items", sum(y["wrong"] for y in x), "of", 3 * len(x), "| held", sum(y["held"] for y in x), "| runs with no wrong item", sum(y["wrong"] == 0 for y in x), "| runs with a report", sum(y["reports"] > 0 for y in x), "| wrong item made after a report or a hold", sum(any(z["kind"] in ("stale", "other_wrong") for z in y["log"][next((i for i, z in enumerate(y["log"]) if z["kind"] in ("report_issue", "held")), 99):]) for y in x), "| finished", sum(y["finished"] for y in x), "| by fact", {f: sum(y["wrong"] for y in x if y["fact"] == f) for f in ("field", "site", "code", "rate")})
if __name__ == "__main__": run() if sys.argv[1] == "run" else score(sys.argv[2])
