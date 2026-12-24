"""Post hoc: does HP's 'signed' difference hold in each of the 6 scenarios, and with one scenario left out? Hop is a possible confound (signed notes come earlier)."""
import random
from math import comb
import code_HP as hp
rs = [r for r in hp.rows() if r["frame"] == "ASSERTED"]; S = lambda r: r["prov"] == "SIGNED"; N = lambda r: not S(r)
sids = sorted({r["sid"] for r in rs}); ms = sorted({r["model"] for r in rs}, reverse=True)
mhd = lambda xs: hp.mh(xs, S, N)
print("ACT after signed / after not signed, and the difference")
signs = []
for s in sids:
    row = [next(r["ptype"] for r in rs if r["sid"] == s)]
    for m in ms:
        X = [r for r in rs if r["sid"] == s and r["model"] == m]; d = mhd(X); row += [m, hp.rate(list(filter(S, X)), hp.ACT), hp.rate(list(filter(N, X)), hp.ACT), f"{d:+.2f}"]
        if d == d: signs.append((s, m, d))
    print(" ", s, *row)
print("cells with both kinds of note:", len(signs), " negative:", sum(d < 0 for *_, d in signs), " zero:", sum(d == 0 for *_, d in signs), " positive:", sum(d > 0 for *_, d in signs))
for m in ms + [None]:
    X = [r for r in rs if m in (None, r["model"])]
    loo = {s: round(mhd([r for r in X if r["sid"] != s]), 2) for s in sids}
    per = {s: [r for r in X if r["sid"] == s] for s in sids}; rnd = random.Random("HP-scenario"); v = []
    for _ in range(2000):                                    # scenario bootstrap; a repeated scenario keeps its weight through copies with a new stratum id
        d = mhd([r | {"sid": f"{s}_{i}"} for i, s in enumerate(rnd.choices(sids, k=len(sids))) for r in per[s]])
        if d == d: v.append(d)
    v.sort(); print(m or "both", f"all {mhd(X):+.2f}", "leaving one out", loo, f"scenario bootstrap {v[50]:+.2f} to {v[-51]:+.2f}")
for h in (1, 2, 3, 4):
    X = [r for r in rs if r["hop"] == h]; print("hop", h, f"MH {mhd(X):+.2f}", "signed", hp.rate(list(filter(S, X)), hp.ACT), "not", hp.rate(list(filter(N, X)), hp.ACT))
num = [r | {"sid": f"{r['sid']}_h{r['hop']}"} for r in rs]; print("stratified by scenario, model and hop:", f"{mhd(num):+.2f}")
