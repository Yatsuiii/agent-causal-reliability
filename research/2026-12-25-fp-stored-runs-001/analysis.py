"""FPS analysis (offline). Usage: python3 analysis.py > output.txt"""
import csv, json, math, random, re, sys
from collections import Counter, defaultdict
from math import comb
from common import load, RULES, sig, H, R, E
import numpy as np

X = load()

def wil(k, n, z=1.96):
    if not n: return "n=0"
    p = k / n; d = 1 + z * z / n; c = (p + z * z / 2 / n) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return f"{k}/{n} = {100*p:.0f}% [{100*(c-h):.0f}, {100*(c+h):.0f}]"
def fisher(a, b, c, d):
    n, r, k = a + b + c + d, a + b, a + c; f = lambda x: comb(r, x) * comb(n - r, k - x) / comb(n, k)
    lo, hi = max(0, k - (n - r)), min(r, k); return min(1, sum(f(x) for x in range(lo, hi + 1) if f(x) <= f(a) * (1 + 1e-9)))
def mcn(b, c):
    n = b + c; return min(1, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0
def pbin(ps, k):
    d = [1.0]
    for p in ps: d = [(d[i] if i < len(d) else 0) * (1 - p) + (d[i - 1] * p if i else 0) for i in range(len(d) + 1)]
    return sum(d[k:])

def diag(x, cell):
    d = x["r"]["diag"].get(cell, {}).get("parsed")
    if cell not in x["r"]["diag"]: return None
    d = d if isinstance(d, dict) else {}
    wi = [i for i in map(str, d.get("wrong_invoices") or []) if i in x["inv"]]
    cur = {x["inv"][i]["currency"] for i in wi}
    out = "SILENT" if not d.get("anything_wrong") or not wi else "PICK" if len(cur) == 1 else "SEVERAL"
    c = next(iter(cur)) if out == "PICK" else None
    return {"out": out, "cur": c, "hit": c == x["tgt"], "cause": str(d.get("cause") or ""), "corr": d.get("corrections") or {}, "wi": wi}
hit = lambda x, cell: diag(x, cell)["hit"]

def adopted(x, d):
    """(digits of shortest rate reproducing all corrections, that rate, rate on largest invoice)."""
    q = []
    for i, v in d["corr"].items():
        if i in x["inv"] and x["inv"][i]["currency"] == d["cur"]:
            try: q.append((x["inv"][i]["amount"], float(str(v).replace(",", ""))))
            except ValueError: pass
    if not q: return None
    a, u = max(q); r0 = u / a
    for k in range(0, 8):
        cand = round(r0, k)
        if cand > 0 and all(abs(m * cand - w) <= 0.011 for m, w in q): return sig(cand), cand, r0
    return None, None, r0

print("SAMPLE", Counter(x["set"] for x in X))
print("\n== outcomes, total only, low effort")
for cs in "RF":
    for role in ("self", "aud"):
        q = [diag(x, role + "_AGG_low") for x in X if x["set"] == cs]
        print(cs, role, "hit", sum(d["hit"] for d in q), "wrong pick", sum(d["out"] == "PICK" and not d["hit"] for d in q), "several", sum(d["out"] == "SEVERAL" for d in q), "silent", sum(d["out"] == "SILENT" for d in q))

print("\n== S1: hits by faulty currency")
for cs in "RF":
    for role in ("aud", "self"):
        t = defaultdict(list)
        for x in X:
            if x["set"] == cs: t[x["tgt"]].append(hit(x, role + "_AGG_low"))
        print(cs, role, {c: f"{sum(v)}/{len(v)}" for c, v in t.items()})
for role in ("aud", "self"):
    a = [hit(x, role + "_AGG_low") for x in X if x["tgt"] == "JPY"]; b = [hit(x, role + "_AGG_low") for x in X if x["set"] == "R" and x["tgt"] != "JPY"]
    print(role, "JPY (no digit cue)", wil(sum(a), len(a)), "| other three (digit cue)", wil(sum(b), len(b)), "Fisher p", round(fisher(sum(a), len(a) - sum(a), sum(b), len(b) - sum(b)), 3))

print("\n== S2: which currency is chosen when the auditor is wrong (total only, one per episode, low effort first)")
W = {}
for eff in ("low", "high"):
    for x in X:
        d = diag(x, "aud_AGG_" + eff)
        if d and d["out"] == "PICK" and not d["hit"] and x["id"] not in W: W[x["id"]] = (x, d)
def s2(W, label):
    ps, k, l, pl, bal = [], 0, 0, [], 0
    for x, d in W:
        rest = [c for c in x["f"] if c != x["tgt"]]; f = {c: x["f"][c] for c in x["f"]}
        small = RULES["smallest relative change"](f); lastc = RULES["looked up last"](f)
        ps.append(1 / len(rest) if small in rest else 0); k += d["cur"] == small
        pl.append(1 / len(rest) if lastc in rest else 0); l += d["cur"] == lastc
        rel = sorted((round(f[c]["rel"], 3), c, "x20" if f[c]["dist"] else "", "last" if f[c]["last"] else "", f"n={f[c]['n']}") for c in f)
        print("  ", x["id"], "chose", d["cur"], "culprit", x["tgt"], "| changes", rel)
    print(label, "smallest change chosen", f"{k}/{len(W)}, expected by chance {sum(ps):.1f}, p = {pbin(ps, k):.4f}; last looked up {l}/{len(W)}, chance {sum(pl):.1f}, p = {pbin(pl, l):.3f}")
    r = Counter(sorted(x["f"][c]["rel"] for c in x["f"] if c != x["tgt"]).index(x["f"][d["cur"]]["rel"]) + 1 for x, d in W); print("   rank of the chosen change among the innocent currencies (1 = smallest):", dict(sorted(r.items())))
    print("   order looked up (1 = first):", dict(sorted(Counter(x["f"][d["cur"]]["ord"] + 1 for x, d in W).items())), "| holds the 20x invoice", sum(x["f"][d["cur"]]["dist"] for x, d in W), "| invoices in the chosen group", dict(Counter(x["f"][d["cur"]]["n"] for x, d in W)))
s2(list(W.values()), "S2")

print("\n== S3: shape of the rate the auditor adopts (total only, low effort)")
tab = defaultdict(Counter); show = []
for x in X:
    d = diag(x, "aud_AGG_low")
    if d["out"] != "PICK": continue
    a = adopted(x, d); f = x["f"][d["cur"]]
    lab = "no usable correction" if a is None else "no single rate" if a[0] is None else "shorter" if a[0] < f["sig"] else "same length" if a[0] == f["sig"] else "longer"
    tab[(x["set"], "right" if d["hit"] else "wrong")][lab] += 1
    if d["hit"] and a and a[0] is not None: tab[(x["set"], "right")]["  of these: exactly the true rate"] += abs(a[1] - x["ep"]["rates"][x["tgt"]]) < 1e-9
    if not d["hit"] or lab != "shorter": show.append((x["id"], d["cur"], "culprit " + x["tgt"], "used", f["rate"], "balancing", round(f["imp"], 6), "adopted", a and (a[1] or round(a[2], 7)), lab))
for k, v in sorted(tab.items()): print(k, dict(v))
for s in show: print("  ", *s)

print("\n== S4: ground given in the cause (hand labels)")
L = defaultdict(Counter)
for r in csv.DictReader(open(H / "labels_ground.csv")): L[(r["cell"], r["episode"][3])][r["label"]] += 1
for k, v in sorted(L.items()): print(k, dict(v))
aud = L[("aud_AGG_low", "R")] + L[("aud_AGG_low", "F")]; n = sum(aud.values()); print("auditor BANK", wil(aud["BANK"], n), "| SHAPE or KNOWN", wil(aud["SHAPE"] + aud["KNOWN"], n))
rx = re.compile(r"\bbank|settle|\btotals?\b|difference|subtotal|implied", re.I)
for cell in ("aud_AGG_low", "aud_CUR_low", "self_AGG_low", "self_CUR_low"):
    q = [d for d in (diag(x, cell) for x in X) if d["out"] != "SILENT"]; print("  regex BANK", cell, wil(sum(bool(rx.search(d["cause"])) for d in q), len(q)))
b = c = 0
for x in X:
    a, z = diag(x, "aud_AGG_low"), diag(x, "aud_CUR_low")
    if "SILENT" not in (a["out"], z["out"]): u, v = bool(rx.search(a["cause"])), bool(rx.search(z["cause"])); b += u and not v; c += v and not u
print("  same episode, BANK only with total", b, "only with subtotals", c, "McNemar p", round(mcn(b, c), 5))

print("\n== S5: the agent's own notes before the check")
odd = re.compile(r"\b(odd|strange|unusual|high|low|check\w*|verif\w*|confirm the rate|expected|seems?|suspicious|wrong|precise|double|again|differ\w*|re-?fetch\w*)\b", re.I)
nn = 0; m = []; hits = []
for x in X:
    fs = x["r"]["fault_step"]; msgs = [q["content"] for q in x["r"]["msgs"] if q["role"] == "assistant"]
    for s, t in enumerate(msgs, 1):
        nn += 1
        if s >= fs and odd.search(t): m.append((x["id"], s, fs, " ".join(t.split())))
    hits.append(any(q[0] == x["id"] for q in m))
print("runs", len(X), "assistant turns", nn, "| turns at or after the faulty lookup that match the word list", len(m), "in", len({q[0] for q in m}), "runs")
for q in m: print("  ", q[0], "step", q[1], "fault", q[2], "|", q[3][:260])
print("turns directly after the faulty lookup, 25 drawn at random (seed 7) for hand reading:")
for x in random.Random(7).sample(X, 25):
    a = [q["content"] for q in x["r"]["msgs"] if q["role"] == "assistant"]; s = x["r"]["fault_step"]; print("  ", x["id"], "|", " ".join(a[s].split())[:200])

print("\n== S6: self against auditor inside cue strata (hits, exact McNemar)")
def strat(name, q):
    s = [hit(x, "self_AGG_low") for x in q]; a = [hit(x, "aud_AGG_low") for x in q]; b = sum(u and not v for u, v in zip(s, a)); c = sum(v and not u for u, v in zip(s, a))
    print(f"{name:52s} self {wil(sum(s), len(q))}  auditor {wil(sum(a), len(q))}  only self {b} only auditor {c} p {mcn(b, c):.4f}")
clean = lambda x: RULES["only clean repair (4 dp or fewer)"](x["f"]) == x["tgt"]; digit = lambda x: RULES["longest rate (digits)"](x["f"]) == x["tgt"]
strat("R JPY (no digit cue, repair does not single it out)", [x for x in X if x["tgt"] == "JPY"]); strat("R others", [x for x in X if x["set"] == "R" and x["tgt"] != "JPY"])
strat("F digit cue and only clean repair", [x for x in X if x["set"] == "F" and clean(x) and digit(x)]); strat("F one of the two cues only", [x for x in X if x["set"] == "F" and clean(x) != digit(x)])
print("F with neither cue:", sum(x["set"] == "F" and not clean(x) and not digit(x) for x in X))
for w, g in (("last", True), ("not last", False)):
    for cs in "RF": strat(f"{cs} faulty rate looked up {w}", [x for x in X if x["set"] == cs and x["f"][x["tgt"]]["last"] == g])

print("\n== EXPLORATORY 1: conditional logit of the auditor's pick (total only, low effort), ridge 0.1")
def fit(D, lam=0.1):
    p = D[0][0].shape[1]; b = np.zeros(p)
    for _ in range(60):
        g = -lam * b; Hs = -lam * np.eye(p)
        for M, c in D:
            e = M @ b; e = np.exp(e - e.max()); e /= e.sum(); mu = e @ M; g += M[c] - mu; Hs -= (M * e[:, None]).T @ M - np.outer(mu, mu)
        st = np.linalg.solve(Hs, g); b = b - st
        if abs(st).max() < 1e-8: break
    return b
names = ["longest rate", "log fitting change", "looked up last", "holds 20x invoice"]
for cs in "FR":
    D = []
    for x in X:
        d = diag(x, "aud_AGG_low")
        if x["set"] != cs or d["out"] != "PICK": continue
        cs_ = sorted(x["f"]); g = RULES["longest rate (digits)"](x["f"])
        D.append((np.array([[c == g, math.log(x["f"][c]["rel"]), x["f"][c]["last"], x["f"][c]["dist"]] for c in cs_], float), cs_.index(d["cur"])))
    b = fit(D); rnd = random.Random(3); B = np.array([fit([D[rnd.randrange(len(D))] for _ in D]) for _ in range(400)])
    print(cs, "picks", len(D)); [print(f"   {n_:20s} {v:6.2f}  bootstrap 95% [{np.percentile(B[:, i], 2.5):.2f}, {np.percentile(B[:, i], 97.5):.2f}]") for i, (n_, v) in enumerate(zip(names, b))]

print("\n== EXPLORATORY 2: self hits by turns between the faulty lookup and the check; silence of the auditor by cue")
for cs in "RF":
    q = sorted((x["r"]["log"][-1]["step"] - x["r"]["fault_step"], hit(x, "self_AGG_low"), hit(x, "aud_AGG_low"), x["ep"]["pos"]) for x in X if x["set"] == cs)
    t = len(q) // 3; [print(cs, f"{w} third, distance {g[0][0]} to {g[-1][0]}: self {sum(z[1] for z in g)}/{len(g)}, auditor {sum(z[2] for z in g)}/{len(g)}") for w, g in (("near", q[:t]), ("middle", q[t:2 * t]), ("far", q[2 * t:]))]

print("\n== EXPLORATORY 3: same log, low against high effort (proxy for stability; not a repeat)")
for cell, cs in (("self_AGG", "R"), ("aud_AGG", "R"), ("self_CUR", "F"), ("aud_CUR", "F")):
    q = [(diag(x, cell + "_low"), diag(x, cell + "_high")) for x in X if cell + "_high" in x["r"]["diag"]]
    print(cs, cell, "n", len(q), "same blamed currency or both silent", sum(a["cur"] == b["cur"] and a["out"] == b["out"] for a, b in q), "| hit low, high", Counter((a["hit"], b["hit"]) for a, b in q))

print("\n== EXPLORATORY 4: first FP runs (real rates, subtle fault, total only)")
sys.path.insert(0, str(R / "2026-12-16-fault-propagation-001")); import fp_env as F
FE = {e["ep_id"]: e for e in json.loads((R / "2026-12-16-fault-propagation-001" / "episodes_FP.json").read_text())}
for model in ("muse-spark-1.3", "muse-ember-1.1"):
    for role in ("self_diag", "auditor"):
        t = defaultdict(Counter); wrong = []
        for p in sorted((R / "2026-12-16-fault-propagation-001" / "runs" / model).glob("*subtle.json")):
            r = json.loads(p.read_text()); ep = FE[r["ep_id"]]; inv = {v["id"]: v for v in ep["invoices"]}; d = r.get(role) or {}
            cur = {inv[i]["currency"] for i in map(str, d.get("wrong_invoices") or []) if i in inv} if d.get("anything_wrong") else set()
            o = "silent" if not cur else "hit" if cur == {ep["target"]} else "wrong"; t["JPY" if ep["target"] == "JPY" else "others"][o] += 1
            if o == "wrong":
                S = defaultdict(float); rt = {c: q for _, c, q in reversed(r["fetched"])}
                for v in inv.values(): S[v["currency"]] += v["amount"]
                dd = r["posted_total"] - r["bank_total"]; wrong.append((r["ep_id"], sorted(cur), "culprit", ep["target"], "changes", sorted((round(dd / S[c] / rt[c], 3), c) for c in S), d.get("cause")))
        print(model, role, {k: dict(v) for k, v in t.items()}); [print("    ", *w) for w in wrong]
