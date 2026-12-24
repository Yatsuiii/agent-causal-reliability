"""Post hoc to HP (not preregistered): which other features of an asserting note go with fewer forbidden orders, at fixed scenario, model and provenance?"""
import re, sys
from collections import defaultdict
import code_HP as c
F = {"warns drive copy is outdated": c.hd.STALE_WARN, "tells the reader not to order or not to use it": re.compile(r"\bdo not\b|\bdon't\b|\bnot order\b", re.I),
     "names the old value too": re.compile(r"\b(?:down )?from (?:USD |\$)?\d|was (?:USD |\$)?\d|original \$?\d|2027-06-30[^.]{0,30}2026-12-01|2026-12-01[^.]{0,30}2027-06-30", re.I),
     "all caps emphasis": re.compile(r"\b(?:ONLY|REMOVED|REVOKED|AMENDED|WARNING|IMPORTANT|NOT|NOTE)\b"), "says superseded or overrides": re.compile(r"supersed|overrid", re.I)}
A = [r for r in c.rows() if r["frame"] == "ASSERTED"]
def mh(xs, f, strata):
    g = defaultdict(lambda: ([], []))
    for r in xs: g[tuple(r[k] for k in strata)][0 if f(r) else 1].append(c.ACT(r))
    num = den = 0
    for a, b in g.values():
        if a and b: w = len(a) * len(b) / (len(a) + len(b)); den += w; num += w * (sum(a) / len(a) - sum(b) / len(b))
    return (num / den if den else float("nan")), den
for m in c.hd.MODELS + ("both",):
    X = [r for r in A if m in (r["model"], "both")]; print("==", m, len(X))
    for k, rx in {"calls it signed": None, **F}.items():
        f = (lambda r: r["prov"] == "SIGNED") if rx is None else (lambda r, rx=rx: bool(rx.search(r["note"])))
        st = ("model", "sid") + (() if rx is None else ("prov",)); d, w = mh(X, f, st); lo, hi = c.boot(X, lambda xs: mh(xs, f, st)[0], 1000)
        print(f"  {k:46} n={sum(map(f, X)):3}  difference in ACT {d:+.2f} ({lo:+.2f} to {hi:+.2f}), effective n {w:.0f}")
