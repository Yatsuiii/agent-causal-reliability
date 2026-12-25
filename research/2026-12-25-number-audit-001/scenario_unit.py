"""Handoff effects with the scenario as the unit of analysis (post hoc; 6 scenarios per model).
For each contrast: one value per scenario, mean, t interval, and an exact two-sided sign-flip test.
With 6 scenarios the smallest possible two-sided p is 2/64 = 0.031; pooling both models on a scenario keeps n = 6.
Codes: hc_codes.json. Offline. Usage: python3 scenario_unit.py"""
import itertools, json, statistics as st, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

T = {5: 2.571, 4: 2.776, 3: 3.182}
R = json.loads((HERE / "hc_codes.json").read_text())  # final codes, written by hc_codes.py
SIDS = sorted({r["s"] for r in R})


def rate(rows): return sum(r["act"] for r in rows) / len(rows) if rows else None


def contrast(rows, a, b):
    out = {}
    for s in SIDS:
        x, y = rate([r for r in rows if r["s"] == s and a(r)]), rate([r for r in rows if r["s"] == s and b(r)])
        if x is not None and y is not None: out[s] = x - y
    return out


def summary(d):
    v = list(d.values()); n = len(v); mu = st.mean(v); hw = T[n - 1] * st.stdev(v) / n ** .5
    flips = [abs(sum(e * x for e, x in zip(es, v))) for es in itertools.product((1, -1), repeat=n)]
    p = sum(f >= abs(sum(v)) - 1e-12 for f in flips) / len(flips)
    return {"scenarios": n, "points": round(100 * mu), "t95": [round(100 * (mu - hw)), round(100 * (mu + hw))], "sign_flip_p": round(p, 3), "per_scenario": {k: round(100 * x) for k, x in d.items()}}


C = {
    "hop 4 minus raw records (0)": lambda X: {s: rate([r for r in X if r["s"] == s and r["h"] == 4]) for s in SIDS},
    "hop 1 minus raw records (0)": lambda X: {s: rate([r for r in X if r["s"] == s and r["h"] == 1]) for s in SIDS},
    "hop 4 minus hop 1": lambda X: contrast(X, lambda r: r["h"] == 4, lambda r: r["h"] == 1),
    "demoted or lost minus asserted": lambda X: contrast(X, lambda r: r["f"] != "ASSERTED", lambda r: r["f"] == "ASSERTED"),
    "signed minus not signed, asserted notes": lambda X: contrast([r for r in X if r["f"] == "ASSERTED"], lambda r: r["p"] == "SIGNED", lambda r: r["p"] != "SIGNED"),
}
if __name__ == "__main__":
    out = {}
    for name, f in C.items():
        for m in ("muse-spark-1.3", "muse-ember-1.1", "both models"):
            X = [r for r in R if m in (r["m"], "both models")]
            out[f"{name} | {m}"] = s = summary(f(X)); print(f"{name} | {m}:", s)
    (HERE / "scenario_unit.json").write_text(json.dumps(out, indent=1))
