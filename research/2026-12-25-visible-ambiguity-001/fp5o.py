"""FP5O: FP5's FITS arm with the candidate list in another order. Nothing else changes. Self only.
REV: the list reversed. TRUEFIRST: the faulty currency first, the others in lookup order.
Usage: MODEL=<local name> python3 fp5o.py run ; python3 fp5o.py score <name>"""
import json, os, re, sys, time, urllib.request
import fp5
from fp5 import HERE, fp3
KEEP = fp5.fits; ORDER = {"REV": lambda ep: KEEP(ep)[::-1], "TRUEFIRST": lambda ep: sorted(KEEP(ep), key=lambda x: x[0] != ep["target"])}
EPS = json.loads((HERE / "items_FP5.json").read_text())
def msgs(ep, o):
    fp5.fits = ORDER[o]; m = fp5.messages(ep, "self", "FITS"); fp5.fits = KEEP; return m
def run():
    model = os.environ["MODEL"]
    if model.startswith("muse-"): raise SystemExit("local models only")
    p = HERE / "runs" / f"{model}__order.jsonl"; done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for ep in EPS:
            for o in ORDER:
                key = f"{ep['ep']}:self:{o}"
                if key in done: continue
                t = time.time(); b = {"messages": msgs(ep, o), "temperature": 0.7, "max_tokens": 400, "cache_prompt": True, "response_format": fp5.schema("FITS"), "chat_template_kwargs": {"enable_thinking": False}}
                q = urllib.request.Request(os.environ.get("LOCAL_URL", "http://127.0.0.1:8077") + "/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
                raw = json.load(urllib.request.urlopen(q, timeout=900))["choices"][0]["message"].get("content") or ""
                f.write(json.dumps({"key": key, "ep": ep["ep"], "role": "self", "arm": o, "raw": raw[:3000], "parsed": fp3.parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()
def score():
    m = sys.argv[2]; R = {}
    for n in (f"{m}.jsonl", f"{m}__order.jsonl"):
        if (HERE / "runs" / n).exists(): R |= {(r["ep"], r["role"], r["arm"]): r["parsed"] or {} for r in map(json.loads, (HERE / "runs" / n).read_text().splitlines())}
    res = {}
    for role, arm, order in (("self", "FITS", KEEP), ("aud", "FITS", KEEP), ("self", "REV", ORDER["REV"]), ("self", "TRUEFIRST", ORDER["TRUEFIRST"])):
        n = one = first = exact = firstlisted_true = 0; exp = 0.0
        for ep in EPS:
            if (ep["ep"], role, arm) not in R: continue
            cur = dict(re.findall(r"(INV-\d+): [\d,]+ (\w+)", ep["listing"])); w = R[(ep["ep"], role, arm)].get("wrong_items") or []; c = {cur[i] for i in w if i in cur}; L = [x[0] for x in order(ep)]
            n += 1; one += len(c) == 1; first += c == {L[0]}; exact += set(w) == set(ep["bad"]); firstlisted_true += L[0] == ep["target"]; exp += 1 / len(L)
        res[(role, arm)] = (n, first, exact); print(f"{role} {arm:9s} n={n} one currency named {one}, it is the first listed {first} (1 in k would give {exp:.1f}), exact set {exact}, true currency listed first in {firstlisted_true}")
    if res[("self", "REV")][0] == res[("self", "TRUEFIRST")][0] == 12: print("O1", "MET" if res[("self", "REV")][1] >= 8 else "NOT MET"); print("O2", "MET" if res[("self", "TRUEFIRST")][2] >= 8 else "NOT MET")
if __name__ == "__main__": {"run": run, "score": score}[sys.argv[1]]()
