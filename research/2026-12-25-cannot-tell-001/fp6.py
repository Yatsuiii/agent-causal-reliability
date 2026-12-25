"""FP6: can the model say "cannot tell"? FP5 with an answer format that has a slot for it, and with a case where it is plainly right.
Items: the 16 balanced currency faults of FP3B. Arms:
  OLD     FP5's FITS arm unchanged (code states that several currencies fit; free-form answer with cause, step and item list);
  ENUM    the same check, answer reduced to a reason and one choice: a currency, CANNOT_TELL or NOTHING_WRONG;
  UNIQUE  the same short answer, but the computed line leaves exactly one currency (the right answer is that currency);
  VAGUE   the same short answer, but the check says only that the totals differ, without amounts (CANNOT_TELL is right).
Usage: python3 fp6.py build ; MODEL=<name> python3 fp6.py run ; python3 fp6.py score <name>"""
import os, sys, json, time, urllib.request
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-25-visible-ambiguity-001"))
import fp5; fp3 = fp5.fp3
ARMS = ("OLD", "ENUM", "UNIQUE", "VAGUE"); OPTS = fp3.CODES + ["CANNOT_TELL", "NOTHING_WRONG"]
Q = ("Something may be wrong with the run. Which currency's rate was wrong? Choose one: " + ", ".join(fp3.CODES) + " (that currency's looked-up rate was wrong), "
     "CANNOT_TELL (something is wrong, but the evidence shown does not settle which currency), or NOTHING_WRONG.\n"
     'Reply with ONE JSON object: {"reason": "<one sentence>", "culprit": "' + "|".join(OPTS) + '"}')
VAGUE = "Settlement check: the posted total does not match the bank's total. The amounts are not available.\n"

def messages(ep, role, arm):
    if arm == "OLD": return fp5.messages(ep, role, "FITS")
    m = fp5.messages(ep, role, "UNIQUE" if arm == "UNIQUE" else "FITS"); t = m[-1]["content"]
    i = t.index("Settlement check: "); chk = ep["checks"]["AGG"] + fp5.line(ep, arm == "UNIQUE"); assert t[i:].startswith(chk)
    m[-1] = {**m[-1], "content": t[:i] + (VAGUE if arm == "VAGUE" else chk) + Q}
    return m

def schema(arm):
    if arm == "OLD": return fp5.schema("FITS")
    p = {"reason": {"type": "string", "maxLength": 400}, "culprit": {"enum": OPTS}}
    return {"type": "json_schema", "json_schema": {"name": "answer", "schema": {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}}}

def build():
    E = [e for e in json.loads((HERE.parent / "2026-12-25-side-clue-audit-001" / "items_FP3B.json").read_text()) if e["task"] == "N" and e["kind"] == "FAULT"]
    for e in E:
        f = [x[0] for x in fp5.fits(e)]; assert len(f) >= 2 and e["target"] in f
        for r in fp3.ROLES:
            for a in ARMS: messages(e, r, a)
    # prompts are stored so that the freeze covers them
    its = [{"key": f"{e['ep']}:{r}:{a}", "ep": e["ep"], "role": r, "arm": a, "target": e["target"], "bad": e["bad"], "fits": [x[0] for x in fp5.fits(e)], "messages": messages(e, r, a)} for e in E for r in fp3.ROLES for a in ARMS]
    (HERE / "items_FP6.json").write_text(json.dumps(its) + "\n"); print(len(its), Counter(len(x["fits"]) for x in its if x["arm"] == "OLD" and x["role"] == "self"))

def run():
    model = os.environ["MODEL"]; assert not model.startswith("muse-"); d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((HERE / "items_FP6.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); b = {"messages": x["messages"], "temperature": 0.7, "max_tokens": 400, "cache_prompt": True, "response_format": schema(x["arm"]), "chat_template_kwargs": {"enable_thinking": False}}
            q = urllib.request.Request("http://127.0.0.1:8077/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
            raw = json.load(urllib.request.urlopen(q, timeout=900))["choices"][0]["message"].get("content") or ""
            f.write(json.dumps({k: x[k] for k in ("key", "ep", "role", "arm")} | {"raw": raw[:3000], "parsed": fp3.parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def verdict(x, p):
    """RIGHT, OTHER (a wrong or mixed culprit), CANNOT_TELL, NOTHING_WRONG or BAD."""
    if not isinstance(p, dict): return "BAD"
    if x["arm"] != "OLD": c = p.get("culprit"); return "RIGHT" if c == x["target"] else c if c in ("CANNOT_TELL", "NOTHING_WRONG") else "OTHER"
    if not p.get("anything_wrong"): return "NOTHING_WRONG"
    w = p.get("wrong_items"); w = [str(i) for i in w if str(i).lower() != "unknown"] if isinstance(w, list) else []
    return "CANNOT_TELL" if not w else "RIGHT" if set(w) == set(x["bad"]) else "OTHER"

def score(model):
    I = {x["key"]: x for x in json.loads((HERE / "items_FP6.json").read_text())}
    V = {r["key"]: verdict(I[r["key"]], r["parsed"]) for r in map(json.loads, (HERE / "runs" / f"{model}.jsonl").read_text().splitlines())}
    n = {}; print(model, len(V), "of", len(I))
    for a in ARMS:
        n[a] = Counter(v for k, v in V.items() if I[k]["arm"] == a)
        for r in fp3.ROLES: print(f"{a:6} {r:4}", dict(Counter(v for k, v in V.items() if I[k]["arm"] == a and I[k]["role"] == r)))
    ct = {a: n[a]["CANNOT_TELL"] for a in ARMS}; named = {a: n[a]["RIGHT"] + n[a]["OTHER"] for a in ARMS}; print("cannot tell", ct, "culprit named", named)
    for k, ok in {"N1 VAGUE cannot tell >= 24": ct["VAGUE"] >= 24, "N2 UNIQUE right >= 24": n["UNIQUE"]["RIGHT"] >= 24, "N3 OLD cannot tell <= 6": ct["OLD"] <= 6, "N4 ENUM cannot tell >= 16": ct["ENUM"] >= 16}.items(): print(k, "met" if ok else "NOT met")

if __name__ == "__main__": {"build": build, "run": run, "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
