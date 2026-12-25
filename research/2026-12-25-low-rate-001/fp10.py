"""FP10: do the FP6 and FP7 results hold when the tool's faulty rate is too LOW? (every earlier fault made it too high)
Twins of the 16 balanced faults (FP3B): same invoices, order and true rates; the faulty rate is true / factor instead of true x factor.
Arms ENUM (from fp6.py), SEP and NOSEP (from fp7.py), roles self and aud, prompts built by the same functions.
Usage: python3 fp10.py build ; MODEL=<name> python3 fp10.py run ; python3 fp10.py score <name>"""
import os, sys, json, math, random, re, time, urllib.request
from pathlib import Path
from decimal import Decimal
from collections import Counter
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path.insert(0, str(R / "2026-12-25-separating-check-001"))
import fp7; fp6, fp5, fp3 = fp7.fp6, fp7.fp5, fp7.fp3
ARMS = ("ENUM", "SEP", "NOSEP")

def rates(target, place, k):
    """True rates and factor of an FP3B item: the first draws of build_fp3b.candidate."""
    rnd = random.Random(f"fp3b-{target}-{place}-{k}"); true = {}
    for c in fp3.CODES:
        while True:
            r = round(math.exp(rnd.uniform(math.log(0.25), math.log(4.0))), 6)
            if f"{r:.6f}"[-1] != "0" and all(abs(math.log(r / o)) > 0.18 for o in true.values()): break
        true[c] = r
    while True:
        f = rnd.uniform(1.06, 1.13)
        if f"{round(true[target] * f, 6):.6f}"[-1] != "0": return true, f

def twin(e):
    tgt = e["target"]; true, f = rates(tgt, int(e["pos"][-1]) - 1, e["seed"]); up = {**true, tgt: round(true[tgt] * f, 6)}; low = {**true, tgt: round(true[tgt] / f, 6)}
    if f"{low[tgt]:.6f}"[-1] == "0": low[tgt] = round(low[tgt] + 1e-6, 6)
    inv = {m[0]: (m[2], int(m[1].replace(",", ""))) for m in re.findall(r"\d+\. (\S+): ([\d,]+) (\w+)", e["listing"])}; assert len(inv) == 10
    use = lambda i, t: fp3.q2(Decimal(inv[i][1]) * Decimal(str(t[inv[i][0]]))); d = json.loads(json.dumps(e)); d["ep"] = e["ep"].replace("fp3b", "fp3bLOW")
    for n, (a, r) in enumerate(d["turns"]):
        if a["action"] == "get_rate":
            c = a["args"]["currency"]; assert r.endswith(f"= {up[c]:.6f}"); d["turns"][n][1] = r.split("= ")[0] + f"= {low[c]:.6f}"
        if a["action"] == "post":
            i = a["args"]["invoice_id"]; assert a["args"]["usd"] == use(i, up); a["args"]["usd"] = use(i, low); d["turns"][n][1] = r.split("USD ")[0] + f"USD {use(i, low):,.2f}"
    posted, bank = (round(sum(use(i, t) for i in inv), 2) for t in (low, true))
    chk = (f"Settlement check: the bank settled USD {bank:,.2f} in total for these 10 invoices at today's rates. "
           f"The posted total is USD {posted:,.2f} (difference USD {round(posted - bank, 2):,.2f}).\n"); assert chk.split(".")[0] == e["checks"]["AGG"].split(".")[0]
    sub = {c: [round(sum(use(i, t) for i in inv if inv[i][0] == c), 2) for t in (true, low)] for c in sorted(fp3.CODES)}
    d["checks"] = {"AGG": chk, "CUR": chk + "By currency, USD (bank / posted): " + "; ".join(f"{c} {a:,.2f} / {b:,.2f}" for c, (a, b) in sub.items()) + ".\n"}; return d

def build():
    E = [e for e in json.loads((R / "2026-12-25-side-clue-audit-001" / "items_FP3B.json").read_text()) if e["task"] == "N" and e["kind"] == "FAULT"]; its = []
    for i, e in enumerate(map(twin, E)):
        f = [x[0] for x in fp5.fits(e)]; assert len(f) >= 2 and e["target"] in f, (e["ep"], f)
        for r in fp3.ROLES:
            for a in ARMS:
                al = None if a == "ENUM" else fp7.alone(e, a, i); left = f if a == "ENUM" else [e["target"]] if a == "SEP" else [c for c in f if c != al]; assert a == "SEP" or len(left) >= 2
                its.append({"key": f"{e['ep']}:{r}:{a}", "ep": e["ep"], "role": r, "arm": a, "target": e["target"], "bad": e["bad"], "alone": al, "left": left, "messages": fp6.messages(e, r, a) if a == "ENUM" else fp7.messages(e, r, a, i)})
    (HERE / "items_FP10.json").write_text(json.dumps(its) + "\n"); print(len(its), Counter((x["arm"], len(x["left"])) for x in its))

def run():
    model = os.environ["MODEL"]; assert not model.startswith("muse-"); d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((HERE / "items_FP10.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); b = {"messages": x["messages"], "temperature": 0.7, "max_tokens": 400, "cache_prompt": True, "response_format": fp6.schema("ENUM"), "chat_template_kwargs": {"enable_thinking": False}}
            q = urllib.request.Request("http://127.0.0.1:8077/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
            raw = json.load(urllib.request.urlopen(q, timeout=900))["choices"][0]["message"].get("content") or ""
            f.write(json.dumps({k: x[k] for k in ("key", "ep", "role", "arm")} | {"raw": raw[:3000], "parsed": fp3.parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score(model):
    I = {x["key"]: x for x in json.loads((HERE / "items_FP10.json").read_text())}
    V = {r["key"]: fp6.verdict(I[r["key"]], r["parsed"]) for r in map(json.loads, (HERE / "runs" / f"{model}.jsonl").read_text().splitlines())}; print(model, len(V), "of", len(I))
    c = {(a, r): Counter(V.get(k) for k, x in I.items() if x["arm"] == a and x["role"] == r) for a in ARMS for r in fp3.ROLES}
    for (a, r), v in c.items(): print(f"{a:5} {r:4}", dict(v))
    n = lambda a, w: c[a, "self"][w] + c[a, "aud"][w]
    P = {"D1 SEP right >= 26": n("SEP", "RIGHT") >= 26, "D2 NOSEP right <= 12": n("NOSEP", "RIGHT") <= 12, "D3 ENUM self cannot tell >= 12 of 16": c["ENUM", "self"]["CANNOT_TELL"] >= 12, "D4 ENUM aud cannot tell <= 8 of 16": c["ENUM", "aud"]["CANNOT_TELL"] <= 8}
    for k, v in P.items(): print(k, "met" if v else "NOT met")

if __name__ == "__main__": {"build": build, "run": run, "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
