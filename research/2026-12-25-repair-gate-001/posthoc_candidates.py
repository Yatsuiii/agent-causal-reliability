"""Post hoc, not preregistered: how many currencies could explain the total-only difference with ONE plausible wrong rate, and does that track the diagnosis?
Same stored FP2 and MT episodes as rg.py. A currency fits when the single corrected rate that balances the total lies within B of the rate used."""
import sys, json
from pathlib import Path
from collections import defaultdict
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "2026-12-21-fp-miss-anatomy-001"))
from code_FPM import RUNS, EPS, E
out = {(r["ep"], r["cell"]): [] for r in []}; rows = json.loads((H / "rg_rows.json").read_text()); byep = defaultdict(list)
for r in rows: byep[(r["ep"], r["cset"])].append(r)
X = {}
for p in RUNS:
    r = json.loads(p.read_text()); ep = EPS[r["ep_id"]]
    if "log" not in r or not ep["fault"] or (r["ep_id"], ep["cset"]) in X: continue
    truth = {v["id"]: E.true_usd(ep, v) for v in ep["invoices"]}; cur = {v["id"]: v["currency"] for v in ep["invoices"]}; posts = r["final_posts"]
    if sum(abs(posts.get(i, 0) - truth[i]) for i in truth) < 0.05: continue
    d = sum(truth.values()) - sum(posts.get(i, 0) for i in truth); S = defaultdict(float); bad = set()
    for i in truth:
        S[cur[i]] += posts.get(i, 0)
        if abs(posts.get(i, 0) - truth[i]) > max(0.02, 0.005 * truth[i]): bad.add(cur[i])
    X[(r["ep_id"], ep["cset"])] = ({c: d / S[c] for c in S if S[c]}, bad)
print("distinct fault episodes", len(X), "| currencies per episode", sorted({len(v[0]) for v in X.values()}), "| wrong currencies per episode", sorted({len(v[1]) for v in X.values()}))
for B in (.05, .10, .15, .20, .30, .50):
    n = [sum(abs(x) <= B for x in v[0].values()) for v in X.values()]; true_in = sum(any(abs(v[0][c]) <= B for c in v[1]) for v in X.values())
    uniq = [v for v in X.values() if sum(abs(x) <= B for x in v[0].values()) == 1]; right = sum(next(c for c, x in v[0].items() if abs(x) <= B) in v[1] for v in uniq)
    print(f"bound {B:.0%}: true currency fits {true_in}/{len(X)}, one candidate {len(uniq)} (right {right}), several {sum(k > 1 for k in n)}, none {n.count(0)}")
print("true relative change:", sorted(round(v[0][c], 3) for v in X.values() for c in v[1]))
for role in ("self", "aud"):
    for lab, f in (("1 candidate within 15%", lambda k: k == 1), ("2+", lambda k: k > 1)):
        q = [r for e, v in X.items() if f(sum(abs(x) <= .15 for x in v[0].values())) for r in byep[e] if r["cell"] == role + "_AGG_low"]
        print(role, lab, "n", len(q), "healed", sum(r["out"] == "HEALED" for r in q), "worse", sum(r["out"] == "WORSE" for r in q), "no proposal", sum(r["out"] == "NONE" for r in q))
for r in rows:
    if r["out"] == "WORSE" and (r["ep"], r["cset"]) in X: print("worse", r["ep"], r["cell"], {c: round(x, 3) for c, x in X[(r["ep"], r["cset"])][0].items()}, "true", X[(r["ep"], r["cset"])][1])
