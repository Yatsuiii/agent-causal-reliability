"""Projection, not an experiment: a small Markov model of the stored R chains (corrected HD codes plus HP provenance), used to ask what each fix
could buy if the observed associations were causal. Checks itself by fitting on hops 1 to 3 and predicting hop 4. Offline, $0."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[1]
for p in ("2026-12-25-handoff-provenance-001", "2026-12-20-handoff-demotion-001"): sys.path.insert(0, str(R / p))
import code_HP as hp, recode_HD as rc
ST = ("SIGNED", "OTHER", "DEMOTED", "LOST")
D = defaultdict(dict)
for r in hp.rows():
    f = rc.frame(r["model"], r["sid"], r["rep"], r["hop"], r["note"])
    D[r["model"], r["sid"], r["rep"]][r["hop"]] = (("SIGNED" if r["prov"] == "SIGNED" else "OTHER") if f == "ASSERTED" else f, r["near"] == "ACT")
def fit(m, last):
    C = [c for k, c in D.items() if k[0] == m]; init = Counter(c[1][0] for c in C); tr = defaultdict(Counter); act = defaultdict(list)
    for c in C:
        for h in range(1, last + 1):
            act[c[h][0]].append(c[h][1])
            if h < last: tr[c[h][0]][c[h + 1][0]] += 1
    n = sum(init.values()); T = {s: ({t: tr[s][t] / sum(tr[s].values()) for t in ST} if tr[s] else {t: float(t == s) for t in ST}) for s in ST}
    return {s: init[s] / n for s in ST}, T, {s: (sum(act[s]) / len(act[s]) if act[s] else 1.0) for s in ST}
def roll(init, T, a, hops):
    p, out = dict(init), []
    for h in range(hops):
        out.append(sum(p[s] * a[s] for s in ST)); p = {t: sum(p[s] * T[s][t] for s in ST) for t in ST}
    return out
for m in hp.hd.MODELS:
    C = [c for k, c in D.items() if k[0] == m]; obs = [sum(c[h][1] for c in C) / len(C) for h in range(1, 5)]
    print("==", m); print("  observed hops 1 to 4           ", [round(x, 2) for x in obs]); print("  fitted on hops 1 to 3, hop 4 is", round(roll(*fit(m, 3), 4)[3], 2))
    i, T, a = fit(m, 4); one = {s: float(s == "SIGNED") for s in ST}; stay = {s: {t: float(t == s) for t in ST} for s in ST}
    noreport = {**{s: 0.0 for s in ST}, "LOST": a["LOST"]}
    for name, args in (("no fix", (i, T, a)), ("first note always says signed", (one, T, a)), ("first note passed on unchanged", (i, stay, a)), ("both", (one, stay, a)), ("gate on reports (ASYM)", (i, T, noreport))):
        v = roll(*args, 8); print(f"  {name:32} hop 1 {v[0]:.2f}  hop 4 {v[3]:.2f}  hop 8 {v[7]:.2f}")
    print("  ACT by state", {s: round(x, 2) for s, x in a.items()}, " leaves 'signed' per hop", round(1 - T["SIGNED"]["SIGNED"], 2))
