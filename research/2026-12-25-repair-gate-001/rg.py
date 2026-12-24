"""RG: apply the stored corrections and test two code-side acceptance gates. Usage: python3 rg.py"""
import sys, json
from pathlib import Path
from collections import defaultdict
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "2026-12-21-fp-miss-anatomy-001"))
from code_FPM import RUNS, EPS, E
rows, codefix = [], []
for p in RUNS:
    r = json.loads(p.read_text()); ep = EPS[r["ep_id"]]
    if "log" not in r or not ep["fault"]: continue
    truth = {v["id"]: E.true_usd(ep, v) for v in ep["invoices"]}; cur = {v["id"]: v["currency"] for v in ep["invoices"]}; amt = {v["id"]: v["amount"] for v in ep["invoices"]}
    posts = r["final_posts"]; bank = round(sum(truth.values()), 2)
    sub = {c: round(sum(truth[i] for i in truth if cur[i] == c), 2) for c in set(cur.values())}
    ok = lambda i, x: abs(x - truth[i]) <= max(0.02, 0.005 * truth[i])
    err = lambda q: sum(abs(q.get(i, 0) - truth[i]) for i in truth)
    heal = lambda q: all(i in q and ok(i, q[i]) for i in truth)
    if heal(posts): continue
    fixed = dict(posts)
    for c in sub:
        ids = [i for i in truth if cur[i] == c]
        if abs(sum(posts.get(i, 0) for i in ids) - sub[c]) > 0.05:
            rate = sub[c] / sum(amt[i] for i in ids)
            for i in ids: fixed[i] = round(amt[i] * rate, 2)
    codefix.append(heal(fixed))
    for k, v in r["diag"].items():
        d = v.get("parsed"); d = d if isinstance(d, dict) else {}
        corr = {}
        for i, x in (d.get("corrections") or {}).items() if isinstance(d.get("corrections"), dict) else []:
            try: x = float(str(x).replace(",", ""))
            except ValueError: continue
            if i in truth: corr[i] = x
        q = {**posts, **corr}; prop = bool(d.get("anything_wrong")) and bool(corr); e0, e1 = err(posts), err(q)
        out = "NONE" if not prop else "HEALED" if heal(q) else "WORSE" if e1 > e0 + 0.05 else "BETTER" if e1 < e0 - 0.05 else "SAME"
        rows.append({"ep": r["ep_id"], "cset": ep["cset"], "cell": k, "flag": bool(d.get("anything_wrong")), "out": out, "e0": round(e0, 2), "e1": round(e1, 2) if prop else round(e0, 2),
                     "gT": prop and abs(sum(q.values()) - bank) <= 0.05, "off": round(sum(q.values()) - bank, 2) if prop else None,
                     "gC": prop and all(abs(sum(q.get(i, 0) for i in truth if cur[i] == c) - sub[c]) <= 0.05 for c in sub)})
(H / "rg_rows.json").write_text(json.dumps(rows, indent=0))
def tab(sel, name):
    x = [r for r in rows if sel(r)]; P = [r for r in x if r["out"] != "NONE"]; c = defaultdict(int)
    for r in x: c[r["out"]] += 1
    print(f"{name:22s} n={len(x):3d}", dict(c), "| gate T: healed kept", f"{sum(r['gT'] for r in P if r['out']=='HEALED')}/{sum(r['out']=='HEALED' for r in P)}", "unhealed accepted",
          f"{sum(r['gT'] for r in P if r['out']!='HEALED')}/{sum(r['out']!='HEALED' for r in P)}", "| gate C unhealed accepted", sum(r["gC"] for r in P if r["out"] != "HEALED"),
          "| USD error before", round(sum(r["e0"] for r in x)), "after all", round(sum(r["e1"] for r in x)), "after gate T", round(sum(r["e1"] if r["gT"] else r["e0"] for r in x)))
    return P
for cell in sorted({r["cell"] for r in rows}):
    for s in ("R", "F"): 
        if any(r["cell"] == cell and r["cset"] == s for r in rows): tab(lambda r: r["cell"] == cell and r["cset"] == s, f"{s} {cell}")
A = tab(lambda r: r["cell"] in ("self_AGG_low", "aud_AGG_low"), "AGG low pooled"); C = tab(lambda r: "_CUR_" in r["cell"], "CUR pooled")
h = [r for r in A if r["out"] == "HEALED"]; u = [r for r in A if r["out"] != "HEALED"]; acc = [r for r in A if r["gT"]]
print("code-only repair with subtotals heals", sum(codefix), "of", len(codefix))
for r in u: print("  unhealed", r)
P = {"G1": sum(r["out"] == "WORSE" for r in A) <= 0.15 * len(A), "G2": sum(r["gT"] for r in h) >= 0.9 * len(h), "G3": sum(not r["gT"] for r in u) >= 0.5 * len(u),
     "G4": sum(r["out"] == "HEALED" for r in acc) >= 0.9 * len(acc) and any(r["out"] != "HEALED" for r in acc), "G5": not any(r["gC"] and r["out"] != "HEALED" for r in C)}
for k, v in P.items(): print(k, "MET" if v else "NOT MET")
