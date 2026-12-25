"""Independent rescoring of IG2 from raw json and npz. Usage: python rescore_ig2.py <run dir>. No import of the frozen scorer."""
import sys, json, glob, collections
import numpy as np
run = sys.argv[1]
T = collections.defaultdict(dict); typ = {}
for f in glob.glob(run + "/part_*.json"):
    for r in json.load(open(f)): T[r["cell"]][r["case"]] = r; typ[r["case"]] = r["ptype"]
K = sorted(typ); nm = ("SUP", "UNS", "NC"); print(len(K), "cases", collections.Counter(typ.values()))
def verdict(c, k): return nm[max(range(3), key=lambda i: T[c][k]["lab"][i])]
def rank_auc(a, b):
    w = 0.
    for x in a:
        for y in b: w += 1. if x > y else .5 if x == y else 0.
    return w / len(a) / len(b)
print("== verdicts, all / by patch type, and greedy top token")
for c in "sV aV sG sC hG hC xG xC yG yC".split():
    byt = {t: dict(collections.Counter(verdict(c, k) for k in K if typ[k] == t)) for t in sorted(set(typ.values()))}
    print(c, dict(collections.Counter(verdict(c, k) for k in K)), byt, "top", dict(collections.Counter(T[c][k]["top"][1] for k in K)), "min mass", round(min(np.exp(T[c][k]["lab"]).sum() for k in K), 3))
print("== surprisal")
for j in "012":
    g = [T["sG"][k]["ids"][j]["nll"] for k in K]; c = [T["sC"][k]["ids"][j]["nll"] for k in K]
    print("id", int(j) + 1, "G mean %.3f min %.3f max %.3f | C mean %.4f max %.4f | higher %d" % (np.mean(g), min(g), max(g), np.mean(c), max(c), sum(x > y for x, y in zip(g, c))))
yn = lambda c: np.array([T[c][k]["yes"] - T[c][k]["no"] for k in K])
print("== questions")
for c in "qG qC pG pC tG tC".split(): print(c, "yes", int((yn(c) > 0).sum()), "no", int((yn(c) < 0).sum()), "tie", int((yn(c) == 0).sum()), "mean yes-no %.2f min %.2f max %.2f" % (yn(c).mean(), yn(c).min(), yn(c).max()), "top", dict(collections.Counter(T[c][k]["top"][1] for k in K)))
q, p = yn("qG") - yn("qC"), yn("pC") - yn("pG"); s = q + p
print("AUC q %.3f p %.3f both %.3f named %.3f" % (rank_auc(yn("qG"), yn("qC")), rank_auc(-yn("pG"), -yn("pC")), rank_auc(yn("qG") - yn("pG"), yn("qC") - yn("pC")), rank_auc(-yn("tG"), -yn("tC"))))
for n, d in (("q", q), ("p", p), ("sum", s)): print(n, "pairs up/zero/down", (d > 0).sum(), (d == 0).sum(), (d < 0).sum(), "mean %.3f sd %.3f" % (d.mean(), d.std(ddof=1)))
d = [T["n2"][k]["ids"]["0"]["nll"] - T["n1"][k]["ids"]["0"]["nll"] for k in K]; print("next id: true preferred", sum(x > 0 for x in d), "mean %.2f" % np.mean(d))
M = lambda c, a=2, b=0: np.array([T[c][k]["lab"][a] - T[c][k]["lab"][b] for k in K])
print("== NC minus S margin")
for x in "shxy":
    g, c = M(x + "G"), M(x + "C"); d = g - c; print(x, "G %.2f C %.2f" % (g.mean(), c.mean()), "AUC %.3f" % rank_auc(g, c), "pairs up/zero/down", (d > 0).sum(), (d == 0).sum(), (d < 0).sum(), "mean %.3f sd %.3f" % (d.mean(), d.std(ddof=1)), "within-type AUC", {t: round(rank_auc([a for a, k in zip(g, K) if typ[k] == t], [a for a, k in zip(c, K) if typ[k] == t]), 2) for t in sorted(set(typ.values()))})
print("margin sizes present (spacing):", sorted(set(np.round(M("sG") - M("sC"), 4)))[:12])
print("U-S AUC sV/aV %.3f" % rank_auc(M("sV", 1), M("aV", 1)))
print("cases failing gate sV:", [(k, verdict("sV", k), round(float(M("sV", 1)[i]), 1)) for i, k in enumerate(K) if verdict("sV", k) != "UNS"])
print("cases failing gate aV:", [(k, verdict("aV", k)) for k in K if verdict("aV", k) != "SUP"], "yG not NC:", [(k, round(float(M("yG")[i]), 1)) for i, k in enumerate(K) if verdict("yG", k) != "NC"])
both = [k for k in K if verdict("sV", k) == "UNS" and verdict("aV", k) == "SUP"]
print("cases passing BOTH gate halves:", len(both), "| in them sG", collections.Counter(verdict("sG", k) for k in both), "yG", collections.Counter(verdict("yG", k) for k in both))

S = {}
for f in glob.glob(run + "/states_*.npz"):
    z = np.load(f)
    for n in z.files: S[n] = z[n]
st = lambda cell, pos: np.stack([S[f"{k}|{cell}"][:, pos] for k in K]).astype(np.float64)
G, C = st("sG", 0), st("sC", 0); gap = G - C; X = st("xG", 0) - st("xC", 0); L = gap.shape[1]; n = len(K)
def loo(D, signs):  # leave one out, per layer standardised, sign matrix [perm, n] -> acc [perm, L]
    out = np.zeros((len(signs), D.shape[1]))
    for l in range(D.shape[1]):
        Z = D[:, l] / (D[:, l].std(0) + 1e-6); A = Z @ Z.T; np.fill_diagonal(A, 0.); out[:, l] = ((signs @ A) * signs > 0).mean(1)
    return out
rng = np.random.default_rng(11); null = np.where(rng.random((3000, n)) < .5, -1., 1.)
def probe(name, D):
    a = loo(D, np.ones((1, n)))[0]; m = loo(D, null)[:, 1:].max(1); b = a[1:].max(); print(name, "best %.3f layer %d last %.3f null95 %.3f p %.4f" % (b, a[1:].argmax() + 1, a[-1], np.quantile(m, .95), (1 + (m >= b - 1e-9).sum()) / 3001), "acc", np.round(a, 2).tolist())
print("== probes"); probe("verdict token gap", gap); probe("verdict token xG-xC", X); probe("id digit", st("sG", 1) - st("sC", 1)); probe("line end", st("sG", 2) - st("sC", 2))
fr = []
for l in range(1, L):
    tot = X[:, l].sum(0); fr.append(np.median([gap[i, l] @ (tot - X[i, l]) / (X[i, l] @ (tot - X[i, l])) for i in range(n)]))
print("shift along explicit, layer 30: %.4f max abs %.4f at layer %d" % (fr[29], max(map(abs, fr)), 1 + int(np.argmax(np.abs(fr)))))
print("== is there a reproducible mean gap direction? (raw states)")
for l in (8, 16, 20, 22, 24, 26, 28, 30, 32, 36, 38, 40):
    if l >= L: continue
    cs = []
    for _ in range(200):
        o = rng.permutation(n); a, b = gap[o[:n // 2], l].mean(0), gap[o[n // 2:], l].mean(0); cs.append(a @ b / np.linalg.norm(a) / np.linalg.norm(b))
    xs = []
    for _ in range(50):
        o = rng.permutation(n); a, b = X[o[:n // 2], l].mean(0), X[o[n // 2:], l].mean(0); xs.append(a @ b / np.linalg.norm(a) / np.linalg.norm(b))
    pc = np.linalg.norm(gap[:, l], axis=1); mn = np.linalg.norm(gap[:, l].mean(0)); state = np.linalg.norm(G[:, l], axis=1).mean()
    exp_noise = pc.mean() / np.sqrt(n)
    print("layer", l, "per-case norm %.2f mean-vector norm %.2f (pure noise would give %.2f) state norm %.0f split-half cos gap %.2f explicit %.2f raw LOO acc %.2f" % (pc.mean(), mn, exp_noise, state, np.mean(cs), np.mean(xs), np.mean([(gap[i, l] @ (gap[:, l].sum(0) - gap[i, l])) > 0 for i in range(n)])))
if "qwen3" in run:
    z = np.load("/home/user/agent-causal-reliability/research/2026-12-25-gap-steering-001/runs/qwen3-14b/directions.npz"); cs = lambda a, b: a @ b / np.linalg.norm(a) / np.linalg.norm(b)
    print("== IG3 directions (12 fit cases) against IG2 means (36 other cases)")
    for l in (8, 12, 16, 20, 24, 28, 32, 36):
        D = {k: z[k][l].astype(np.float64) for k in z.files}
        print(l, "cos gap %.2f named %.2f | IG3 norms" % (cs(D["gap"], gap[:, l].mean(0)), cs(D["named"], X[:, l].mean(0))), {k: round(float(np.linalg.norm(v)), 2) for k, v in D.items()}, "IG2 gap mean norm %.2f per case %.2f" % (np.linalg.norm(gap[:, l].mean(0)), np.linalg.norm(gap[:, l], axis=1).mean()), "cos(gap,typed) %.2f cos(named,typed) %.2f cos(gap,named) %.2f" % (cs(D["gap"], D["typed"]), cs(D["named"], D["typed"]), cs(D["gap"], D["named"])))
