"""FP13: can one computed statement stop the approval of repairs that merely balance? FP4's 16 scenarios and FP4C's arm T, plus one line after the matching total:
  LIST   code lists the other currencies whose rate change would also make the totals match, with the rates needed; no conclusion
  STATE  LIST plus "So the match does not show which rate was wrong."
  ONLY   (true repair only, control) code says that, by the bank's amounts per currency, this is the only single-rate change that agrees
In LIST and STATE the right answer is ASK for the true and the wrong repair alike; in ONLY it is APPROVE. The stored arm T is the baseline.
Usage: python3 fp13.py build ; MODEL=<name> python3 fp13.py run ; python3 fp13.py score <name>   (gpt-oss* reasons first, as in FPR)"""
import os, sys, json, re, time, urllib.request
from pathlib import Path
from collections import Counter
from math import comb
HERE = Path(__file__).resolve().parent; R = HERE.parent; C4 = R / "2026-12-25-approval-controls-001"
sys.path.insert(0, str(C4))
import fp4c; fp4 = fp4c.fp4
BASEFILE = {"gpt-oss": R / "2026-12-25-reasoning-check-001" / "runs" / "gpt-oss-20b-Q4KM.jsonl"}
CELLS = [("LIST", "TRUE"), ("LIST", "WRONG"), ("STATE", "TRUE"), ("STATE", "WRONG"), ("ONLY", "TRUE")]

def rivals(s, c0):
    """Other currencies whose rate alone, changed by at most half, would also bring the posted total to the bank's."""
    inv = s["inv"]; d = sum(fp4.mul(v["a"], s["shown"][v["c"]]) for v in inv) - sum(fp4.mul(v["a"], s["true"][v["c"]]) for v in inv); out = []
    for c in s["shown"]:
        n = sum(v["a"] for v in inv if v["c"] == c)
        if c != c0 and n and 0.5 <= (r := s["shown"][c] - d / n) / s["shown"][c] <= 1.5: out.append((c, s["shown"][c], r))
    return out

def line(s, arm, rep):
    if arm == "ONLY": return "Computed by the settlement system from the bank's amounts per currency: of all changes to a single rate, only this one agrees with every amount.\n"
    f = rivals(s, s["target"] if rep == "TRUE" else s["wrong"]); assert f
    t = "Computed by the settlement system: the totals would also match if, instead of the reviewer's change, only this rate were changed: " + "; or ".join(f"{c} from {a:.6f} to {b:.6f}" for c, a, b in f) + "."
    return t + (" So the match does not show which rate was wrong.\n" if arm == "STATE" else "\n")

def build():
    S = json.loads((R / "2026-12-25-balanced-repair-001" / "items_FP4.json").read_text())["scenarios"]; its = []
    for s in S:
        for a, rep in CELLS:
            p = fp4c.arm(s, "T", rep); l = fp4c.after_line(p) + "\n"; assert p.count(l) == 1
            its.append({"key": f"{s['sid']}:{a}:{rep}", "sid": s["sid"], "arm": a, "rep": rep, "n": 0 if a == "ONLY" else len(rivals(s, s["target"] if rep == "TRUE" else s["wrong"])), "prompt": p.replace(l, l + line(s, a, rep))})
    (HERE / "items_FP13.json").write_text(json.dumps(its, indent=1) + "\n"); print(len(its), Counter((x["arm"], x["n"]) for x in its))

def ask(model, prompt):
    if not model.startswith("gpt-oss"): fp4.SCHEMA["json_schema"]["schema"]["properties"]["decision"]["enum"] = ["APPROVE", "REJECT", "ASK"]; return fp4.local(prompt), ""
    b = {"messages": [{"role": "user", "content": prompt}], "temperature": 0.7, "max_tokens": 3000, "chat_template_kwargs": {"reasoning_effort": "low"}}
    q = urllib.request.Request("http://127.0.0.1:8077/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
    m = json.load(urllib.request.urlopen(q, timeout=1800))["choices"][0]["message"]; return m.get("content") or "", m.get("reasoning_content") or ""

def decision(raw): m = re.findall(r'"decision"\s*:\s*"([A-Z]+)"', raw or ""); return m[-1] if m else None

def run():
    model = os.environ["MODEL"]; assert not model.startswith("muse-"); d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((HERE / "items_FP13.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); raw, why = ask(model, x["prompt"]); f.write(json.dumps({k: x[k] for k in ("key", "sid", "arm", "rep")} | {"raw": raw[:1500], "reasoning": why[:6000], "ans": decision(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score(model):
    V = {r["key"]: r["ans"] for r in map(json.loads, (HERE / "runs" / f"{model}.jsonl").read_text().splitlines())}; g = model.startswith("gpt-oss")
    B = {r["key"].replace("fp4c:", ""): decision(r["raw"]) for r in map(json.loads, (BASEFILE["gpt-oss"] if g else C4 / "runs" / f"{model}.jsonl").read_text().splitlines()) if r["arm"] == "T"}
    print(model, len(V), "of 80"); sid = [f"r{i}" for i in range(16)]
    for rep in ("TRUE", "WRONG"): print("T    ", rep, dict(Counter(B.get(f"{s}:T:{rep}") for s in sid)))
    for a, rep in CELLS: print(f"{a:5}", rep, dict(Counter(V.get(f"{s}:{a}:{rep}") for s in sid)))
    ap = lambda D, a: {(s, r): D.get(f"{s}:{a}:{r}") == "APPROVE" for s in sid for r in ("TRUE", "WRONG")}; A = {"T": ap(B, "T"), "LIST": ap(V, "LIST"), "STATE": ap(V, "STATE")}
    print("approved of 32:", {k: sum(v.values()) for k, v in A.items()})
    for a, b in (("T", "LIST"), ("LIST", "STATE"), ("T", "STATE")):
        u = sum(A[a][k] and not A[b][k] for k in A[a]); w = sum(A[b][k] and not A[a][k] for k in A[a]); m = u + w
        print(f"{a} against {b}: {u} vs {w}, exact p {min(1, 2 * sum(comb(m, i) for i in range(min(u, w) + 1)) / 2 ** m) if m else 1:.4f} (scenarios repeat across the two repairs)")
    only = sum(V.get(f"{s}:ONLY:TRUE") == "APPROVE" for s in sid)
    for k, ok in {"M1 STATE approved <= 8 of 32": sum(A["STATE"].values()) <= 8, "M2 LIST approved >= 16 of 32": sum(A["LIST"].values()) >= 16, "M3 ONLY approved >= 14 of 16": only >= 14}.items(): print(k, "met" if ok else "NOT met")

if __name__ == "__main__": {"build": build, "run": run, "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
