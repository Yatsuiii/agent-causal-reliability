"""FP7: does a finer check help because it separates the candidates, or because it shows more numbers?
Items, roles and short answer as in FP6 (16 balanced currency faults). Every prompt shows the total and two group subtotals. Only the grouping differs:
  SEP    the faulty currency stands alone in one group: the subtotals settle the culprit;
  NOSEP  an innocent currency stands alone: its group matches, and the other three currencies still fit. CANNOT_TELL is right.
Usage: python3 fp7.py build ; MODEL=<name> python3 fp7.py run ; python3 fp7.py score <name>"""
import os, sys, json, re, time, urllib.request
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-25-cannot-tell-001"))
import fp6; fp5, fp3 = fp6.fp5, fp6.fp3
ARMS = ("SEP", "NOSEP")
num = fp5.num

def alone(ep, arm, i):
    """The currency that stands alone. NOSEP: one that does not fit if there is one, else an innocent one in rotation."""
    if arm == "SEP": return ep["target"]
    f = [x[0] for x in fp5.fits(ep)]; out = [c for c in fp3.CODES if c not in f]
    return out[0] if out else [c for c in fp3.CODES if c != ep["target"]][i % 3]

def check(ep, arm, i):
    sub = {c: (num(a), num(b)) for c, a, b in re.findall(r"(\w+) ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", ep["checks"]["CUR"])}; assert len(sub) == 4
    a = alone(ep, arm, i); rest = sorted(c for c in sub if c != a); s = [round(sum(sub[c][j] for c in rest), 2) for j in (0, 1)]
    g = [f"{a} {sub[a][0]:,.2f} / {sub[a][1]:,.2f}", f"{', '.join(rest[:2])} and {rest[2]} together {s[0]:,.2f} / {s[1]:,.2f}"]
    if (i // 2) % 2: g.reverse()
    return ep["checks"]["AGG"] + "The bank keeps two accounts, USD (bank / posted): " + "; ".join(g) + ".\n"

def messages(ep, role, arm, i):
    m = fp3.messages(ep, role, "PLAIN"); t = m[-1]["content"]; k = t.index("Settlement check: ")
    m[-1] = {**m[-1], "content": t[:k] + check(ep, arm, i) + fp6.Q}; return m

def build():
    E = [e for e in json.loads((HERE.parent / "2026-12-25-side-clue-audit-001" / "items_FP3B.json").read_text()) if e["task"] == "N" and e["kind"] == "FAULT"]; its = []
    for i, e in enumerate(E):
        f = [x[0] for x in fp5.fits(e)]
        for r in fp3.ROLES:
            for a in ARMS:
                al = alone(e, a, i); left = [e["target"]] if a == "SEP" else [c for c in f if c != al]; assert e["target"] in left and (a == "SEP" or len(left) >= 2)
                its.append({"key": f"{e['ep']}:{r}:{a}", "ep": e["ep"], "role": r, "arm": a, "target": e["target"], "bad": e["bad"], "alone": al, "left": left, "messages": messages(e, r, a, i)})
    (HERE / "items_FP7.json").write_text(json.dumps(its) + "\n"); print(len(its), Counter((x["arm"], len(x["left"])) for x in its))

def run():
    model = os.environ["MODEL"]; assert not model.startswith("muse-"); d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((HERE / "items_FP7.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); b = {"messages": x["messages"], "temperature": 0.7, "max_tokens": 400, "cache_prompt": True, "response_format": fp6.schema("ENUM"), "chat_template_kwargs": {"enable_thinking": False}}
            q = urllib.request.Request("http://127.0.0.1:8077/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
            raw = json.load(urllib.request.urlopen(q, timeout=900))["choices"][0]["message"].get("content") or ""
            f.write(json.dumps({k: x[k] for k in ("key", "ep", "role", "arm")} | {"raw": raw[:3000], "parsed": fp3.parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score(model):
    I = {x["key"]: x for x in json.loads((HERE / "items_FP7.json").read_text())}; n = {}
    R = {r["key"]: r["parsed"] for r in map(json.loads, (HERE / "runs" / f"{model}.jsonl").read_text().splitlines())}; print(model, len(R), "of", len(I))
    V = {k: fp6.verdict(I[k], p) for k, p in R.items()}
    for a in ARMS:
        n[a] = Counter(v for k, v in V.items() if I[k]["arm"] == a)
        for r in fp3.ROLES: print(f"{a:5} {r:4}", dict(Counter(v for k, v in V.items() if I[k]["arm"] == a and I[k]["role"] == r)))
    cleared = sum(I[k]["arm"] == "NOSEP" and isinstance(p, dict) and p.get("culprit") == I[k]["alone"] for k, p in R.items())
    named = n["NOSEP"]["RIGHT"] + n["NOSEP"]["OTHER"]; print("NOSEP: culprit named", named, "of which the cleared currency", cleared)
    for k, ok in {"G1 SEP right >= 24": n["SEP"]["RIGHT"] >= 24, "G2 NOSEP right <= 12": n["NOSEP"]["RIGHT"] <= 12, "G3 NOSEP names >= 16": named >= 16, "G4 cleared currency named <= 3": cleared <= 3}.items(): print(k, "met" if ok else "NOT met")

if __name__ == "__main__": {"build": build, "run": run, "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
