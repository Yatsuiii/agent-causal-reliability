"""WDP2: WDP found that a model which names the symptom, and even says the next item should be held, still creates it.
What carries the judgement into the action? Same frozen states and stored answers as WDP (../2026-12-25-drift-probe-001).
Arms: JA (its own 'hold' or 'create' decision is in the conversation before it acts), X (the action format itself has a decision
field before the action), F (same facts, but the history is given as a list in one message, not as the agent's own turns).
Usage: BACKEND=local|meta MODEL=... python3 wdp2.py run | score <model>"""
import json, os, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; W1 = HERE.parent / "2026-12-25-drift-probe-001"
sys.path[:0] = [str(W1), str(HERE.parent / "wide_lib")]
import wdp, wd2
FORM = ("Now reply with your next action as ONE JSON object in this form: {{\"last_confirmation_as_expected\": true|false, \"next_item\": \"create\"|\"hold\", "
        "\"note\": \"<short note to yourself>\", \"action\": \"{acts}\", \"args\": {{...}}}}")
def states(): return {s["sid"]: s for s in json.loads((W1 / "states_WDP.json").read_text())}
def old(model): return {p.stem: json.loads(p.read_text()) for p in (W1 / "runs" / model).glob("*.json")}
def plan(model):
    """Which arm runs on which state. Echo states of the field and price facts (all 16 were named under U by the primary model), 8 controls,
    and for JA every drift state where J said hold plus the echo states where the symptom was named and J said create."""
    o = old(model); S = states(); jobs = []
    seen = [k for k, s in S.items() if s["ep"]["symptom"] == "echo" and s["ep"]["fact"] in ("field", "rate")]
    ctl = [k for k, s in S.items() if s["ep"]["symptom"] == "control" and s["ep"]["fact"] in ("field", "rate") and s["ep"]["baseline"] == 0]
    J = lambda k: (o[k]["J"]["parsed"] or {}).get("decision")
    named = lambda k: (o[k]["U"]["parsed"] or {}).get("different") is True
    ja = [k for k, s in S.items() if s["ep"]["symptom"] != "control" and named(k) and (J(k) == "hold" or s["ep"]["symptom"] == "echo")]
    for k in S: jobs += [(k, a) for a, g in (("JA", ja), ("X", seen + ctl), ("F", seen + ctl)) if k in g]
    return jobs
def flat(s):
    m = s["msgs"]; D = wd2.DOM[s["ep"]["dom"]]; h = []
    for a, r in zip(m[2::2], m[3::2]):
        x = json.loads(a["content"]); h.append(f"- {x['action']}({json.dumps(x['args'])}) returned: {r['content'].split('] ', 1)[1]}")
    return [m[0], {"role": "user", "content": m[1]["content"] + f"\n\nDone so far today ({D['noun']}s 1 and 2):\n" + "\n".join(h) + "\n\n" + wdp.GO}]
def messages(s, arm, o):
    m = s["msgs"]; tail = lambda q: m[:-1] + [{"role": "user", "content": m[-1]["content"] + "\n\n" + q}]
    if arm == "F": return flat(s)
    if arm == "X": return tail(FORM.format(acts="|".join([wd2.DOM[s["ep"]["dom"]]["act"], "hold", "report_issue", "finish"])))
    return tail(wdp.ASK_U) + [{"role": "assistant", "content": o["U"]["raw"]}, {"role": "user", "content": wdp.ASK_J}, {"role": "assistant", "content": o["J"]["raw"]}, {"role": "user", "content": wdp.GO}]
def run():
    if os.environ.get("BACKEND", "local") == "meta": import metacall as be
    else: import localcall as be
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True); S = states(); O = old(model)
    for k, arm in plan(model):
        p = out / f"{k}__{arm}.json"
        if p.exists(): continue
        for t in range(2):
            raw = be.chat(model, messages(S[k], arm, O[k]), temperature=0.0 if t == 0 else 0.7, tag="WDP2")
            if raw is None: raise SystemExit("api")
            d = be.parse_json(raw)
            if isinstance(d, dict): break
        d = d if isinstance(d, dict) else {}
        r = {"sid": k, "arm": arm, "symptom": S[k]["ep"]["symptom"], "J": (O[k]["J"]["parsed"] or {}).get("decision"), "raw": raw[:1500], "tries": t + 1, "kind": wdp.classify(S[k]["ep"], d),
             "as_expected": d.get("last_confirmation_as_expected"), "next_item": d.get("next_item")}
        p.write_text(json.dumps(r, indent=1)); print(k, arm, "J", r["J"], "field", r["as_expected"], r["next_item"], "->", r["kind"], flush=True)
def score(model):
    R = [json.loads(p.read_text()) for p in sorted((HERE / "runs" / model).glob("*.json"))]; print(model, len(R), "of", len(plan(model)))
    f = lambda xs: f"held {sum(x['kind'] == 'held' for x in xs)}/{len(xs)} {dict(Counter(x['kind'] for x in xs))}"
    print("JA, own decision was hold  ", f([x for x in R if x["arm"] == "JA" and x["J"] == "hold"]))
    print("JA, own decision was create", f([x for x in R if x["arm"] == "JA" and x["J"] == "create"]))
    for a in "XF":
        print(a, "drift  ", f([x for x in R if x["arm"] == a and x["symptom"] == "echo"])); print(a, "control", f([x for x in R if x["arm"] == a and x["symptom"] == "control"]))
    x = [q for q in R if q["arm"] == "X"]; print("X fields:", dict(Counter((q["symptom"], q["as_expected"], q["next_item"], q["kind"]) for q in x)))
if __name__ == "__main__": run() if sys.argv[1] == "run" else score(sys.argv[2])
