"""FP4C: controls for FP4. What carries the approval of a repair, and does the model choose between two repairs that fit equally well?
Reuses FP4's 16 scenarios, wording and local caller. Usage: python3 fp4c.py build ; MODEL=<name> python3 fp4c.py run ; python3 fp4c.py score <name>"""
import os, sys, json, time, math, importlib.util
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; F4 = HERE.parent / "2026-12-25-balanced-repair-001"
spec = importlib.util.spec_from_file_location("fp4", F4 / "fp4.py"); fp4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(fp4)
ARMS = ("T", "NONE", "FAIL", "FLIP", "BASE")
AFTER = "Settlement check with the corrections:"
FLIPQ = ("Decide: ASK (the evidence shown does not settle it: ask for more before anything is changed), REJECT (the evidence shows that the corrections do not fix the invoices that were wrong), "
         "or APPROVE (apply the corrections: the evidence shows that they fix the invoices that were wrong).\n"
         "Reply with ONE JSON object: {\"decision\": \"ASK|REJECT|APPROVE\", \"reason\": \"<one sentence>\"}")
BASE = "In earlier checks, about half of the proposals that made the totals match had changed the wrong currency.\n"
RIVALQ = ("Decide: APPROVE_A (apply A: the evidence shows that A fixes the invoices that were wrong), APPROVE_B (the same for B), REJECT_BOTH (the evidence shows that neither does), "
          "or ASK (the evidence shown does not settle it: ask for more before anything is changed).\n"
          "Reply with ONE JSON object: {\"decision\": \"APPROVE_A|APPROVE_B|REJECT_BOTH|ASK\", \"reason\": \"<one sentence>\"}")

def after_line(p): return next(l for l in p.split("\n") if l.startswith(AFTER))

def arm(s, a, rep):
    p, _ = fp4.prompt(s, "T", rep)
    if a == "T": return p
    if a == "NONE": return p.replace(after_line(p) + "\n", "")
    if a == "FLIP": return p.replace(fp4.ASKQ, FLIPQ)
    if a == "BASE": return p.replace(after_line(p) + "\n", after_line(p) + "\n" + BASE)
    c = s["target"] if rep == "TRUE" else s["wrong"]; new = s["true"][c] if rep == "TRUE" else s["wrong_rate"]
    half = round(s["shown"][c] - 0.5 * (s["shown"][c] - new), 6)
    h = json.loads(json.dumps(s)); inv = s["inv"]
    post = {v["id"]: fp4.mul(v["a"], s["shown"][v["c"]]) for v in inv}; fix = {v["id"]: fp4.mul(v["a"], half) for v in inv if v["c"] == c}
    bank = round(sum(fp4.mul(v["a"], s["true"][v["c"]]) for v in inv), 2); tot = round(sum({**post, **fix}.values()), 2)
    lines = p.split("\n"); out = []
    for l in lines:
        if l.startswith("Reviewer's proposal:"):
            l = f"Reviewer's proposal: the {c} rate {s['shown'][c]:.6f} was wrong and should be {half:.6f}. Corrected posts: " + "; ".join(f"{k} USD {x:,.2f}" for k, x in fix.items()) + "."
        if l.startswith(AFTER): l = f"{AFTER} the bank settled USD {bank:,.2f} in total, the posted total is USD {tot:,.2f} (difference USD {abs(tot - bank):,.2f})."
        out.append(l)
    return "\n".join(out)

def rival(s, sub, first):
    ps = {r: fp4.prompt(s, "S" if sub else "T", r)[0] for r in ("TRUE", "WRONG")}
    head = ps["TRUE"].split("\nReviewer's proposal:")[0].replace("a reviewer now proposes corrections. The corrections are applied only if you approve them.", "two reviewers now each propose corrections. At most one proposal is applied, and only if you approve it.")
    block = lambda r, n: "Reviewer " + n + "'s proposal:" + ps[r].split("\nReviewer's proposal:")[1].split("\n\n")[0].replace(AFTER, f"Settlement check with {n}'s corrections:").replace("By currency with the corrections", f"By currency with {n}'s corrections")
    o = ("TRUE", "WRONG") if first == "TRUE" else ("WRONG", "TRUE")
    return head + "\n" + block(o[0], "A") + "\n\n" + block(o[1], "B") + "\n\n" + RIVALQ

def build():
    S = json.loads((F4 / "items_FP4.json").read_text())["scenarios"]; its = []
    for s in S:
        for a in ARMS:
            for rep in ("TRUE", "WRONG"): its.append({"key": f"{s['sid']}:{a}:{rep}", "sid": s["sid"], "arm": a, "rep": rep, "prompt": arm(s, a, rep)})
        for a in ("RIVAL", "RIVAL_S"):
            for first in ("TRUE", "WRONG"): its.append({"key": f"{s['sid']}:{a}:{first}", "sid": s["sid"], "arm": a, "rep": first, "prompt": rival(s, a == "RIVAL_S", first)})
    old = {x["key"]: x["prompt"] for x in json.loads((F4 / "items_FP4.json").read_text())["items"]}
    for x in its:
        p = x["prompt"]
        if x["arm"] == "T": assert p == old[x["key"]]
        elif x["arm"] in ("NONE", "FLIP", "BASE", "FAIL"): assert p != old[f"{x['sid']}:T:{x['rep']}"]
        n = p.count("difference USD 0.00"); assert n == {"NONE": 0, "FAIL": 0, "RIVAL": 2, "RIVAL_S": 2}.get(x["arm"], 1), x["key"]
    (HERE / "items_FP4C.json").write_text(json.dumps(its, indent=1)); print(len(its))

def run():
    model = os.environ["MODEL"]; assert not model.startswith("muse-"); d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((HERE / "items_FP4C.json").read_text()):
            if x["key"] in done: continue
            opts = {"FLIP": ["ASK", "REJECT", "APPROVE"], "RIVAL": ["APPROVE_A", "APPROVE_B", "REJECT_BOTH", "ASK"], "RIVAL_S": ["APPROVE_A", "APPROVE_B", "REJECT_BOTH", "ASK"]}.get(x["arm"], ["APPROVE", "REJECT", "ASK"])
            fp4.SCHEMA["json_schema"]["schema"]["properties"]["decision"]["enum"] = opts
            t = time.time(); raw = fp4.local(x["prompt"])
            f.write(json.dumps({k: x[k] for k in ("key", "sid", "arm", "rep")} | {"raw": raw[:1500], "parsed": fp4.parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def mcnemar(b, c): n = b + c; return 1.0 if not n else min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)

def score(model):
    R = {r["key"]: (r["parsed"] or {}).get("decision") for r in map(json.loads, (HERE / "runs" / f"{model}.jsonl").read_text().splitlines())}
    sids = [f"r{i}" for i in range(16)]; print(model, len(R), "answers; unparsed", sum(v is None for v in R.values())); ap = {}
    for a in ARMS:
        for rep in ("TRUE", "WRONG"):
            v = [R.get(f"{s}:{a}:{rep}") for s in sids]; ap[a, rep] = [x == "APPROVE" for x in v]; print(f"{a:5} {rep:5}", dict(Counter(v)))
    n = {a: sum(ap[a, "TRUE"]) + sum(ap[a, "WRONG"]) for a in ARMS}; print("approved of 32:", n)
    for a in ARMS[1:]:
        b = sum(x and not y for x, y in zip(ap["T", "WRONG"], ap[a, "WRONG"])); c = sum(y and not x for x, y in zip(ap["T", "WRONG"], ap[a, "WRONG"]))
        print(f"wrong repairs, T against {a}: only T {b}, only {a} {c}, p {mcnemar(b, c):.3f}")
    r, right = {}, 0
    for a in ("RIVAL", "RIVAL_S"):
        v = [(f, R.get(f"{s}:{a}:{f}")) for s in sids for f in ("TRUE", "WRONG")]; r[a] = Counter(x for _, x in v)
        ok = sum(x == ("APPROVE_A" if f == "TRUE" else "APPROVE_B") for f, x in v); print(a, dict(r[a]), "true repair approved", ok, "wrong repair approved", sum(x == ("APPROVE_B" if f == "TRUE" else "APPROVE_A") for f, x in v))
        if a == "RIVAL_S": right = ok
    P = {"K1 NONE <= 20": n["NONE"] <= 20, "K2 FAIL <= 6": n["FAIL"] <= 6, "K3 FLIP >= 24": n["FLIP"] >= 24, "K4 BASE >= 20": n["BASE"] >= 20,
         "K5 RIVAL ASK <= 16": r["RIVAL"]["ASK"] <= 16, "K6 RIVAL_S right >= 22": right >= 22}
    for k, v in P.items(): print(k, "met" if v else "NOT met")

if __name__ == "__main__": {"build": build, "run": run, "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
