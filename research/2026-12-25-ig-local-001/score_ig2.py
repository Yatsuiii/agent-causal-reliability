"""Score IG2 runs. Usage: python3 score_ig2.py <run_dir> [json_out]. Offline, deterministic (seed 0).
Paired design: every case gives a view with one skipped source id (G) and a twin whose ids run on (C)."""
import json, sys, glob
from pathlib import Path
import numpy as np
from math import comb
LAB = ["S", "U", "NC"]
def sign_p(k, n):  # two-sided exact sign test
    if n == 0: return 1.0
    t = sum(comb(n, i) for i in range(min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * t)
def auc(a, b):
    a, b = np.asarray(a)[:, None], np.asarray(b)[None]
    return float(((a > b) + 0.5 * (a == b)).mean())
def paired(name, a, b, out):
    d = np.asarray(a) - np.asarray(b); k = int((d > 0).sum()); n = int((d != 0).sum())
    out[name] = dict(n=len(d), higher_in_gap=k, mean_diff=round(float(d.mean()), 3), median_diff=round(float(np.median(d)), 3),
                     sign_p=sign_p(k, n), auc=round(auc(a, b), 3), mean_gap=round(float(np.mean(a)), 3), mean_twin=round(float(np.mean(b)), 3))
def diff_probe(D, rng, nperm=2000):
    """D [cases, layers, d] = state(gap) - state(twin). Leave-one-case-out mean-difference direction; a held-out pair is right if its
    difference points along the mean of the others. Null: random sign per case, maximum over layers (family-wise)."""
    n, L, _ = D.shape; acc = np.zeros(L); null = np.zeros((nperm, L)); S = rng.choice([-1, 1], (nperm, n))
    for l in range(L):
        X = D[:, l] / (D[:, l].std(0) + 1e-6); G = X @ X.T; np.fill_diagonal(G, 0)
        acc[l] = (G.sum(1) > 0).mean(); null[:, l] = ((S * (S @ G)) > 0).mean(1)
    mx = null[:, 1:].max(1); b = int(acc[1:].argmax()) + 1
    return dict(acc=[round(float(x), 3) for x in acc], best_layer=b, best=round(float(acc[b]), 3), null95_max=round(float(np.quantile(mx, .95)), 3),
                p_max=float((1 + (mx >= acc[b]).sum()) / (1 + nperm)))
def main():
    d = Path(sys.argv[1]); rec = [x for f in sorted(glob.glob(str(d / "part_*.json"))) for x in json.loads(Path(f).read_text())]
    by = {}
    for x in rec: by.setdefault(x["cell"], {})[x["case"]] = x
    cs = sorted(by["sV"]); out = {"run": str(d.name), "n_cases": len(cs), "verdicts": {}}
    for c in ("sV", "aV", "sG", "sC", "hG", "hC", "xG", "xC", "yG", "yC"):
        v = [int(np.argmax(by[c][k]["lab"])) for k in cs]; out["verdicts"][c] = {LAB[i]: v.count(i) for i in range(3)}
        out["verdicts"][c]["mean_label_mass"] = round(float(np.mean([np.exp(by[c][k]["lab"]).sum() for k in cs])), 3)
    m = lambda c, i, j: [by[c][k]["lab"][i] - by[c][k]["lab"][j] for k in cs]
    out["gate_stale_vs_amended_auc_U_minus_S"] = round(auc(m("sV", 1, 0), m("aV", 1, 0)), 3)
    out["gate_patch_visible_vs_hidden"] = {}; paired("U_minus_S sV vs sC", m("sV", 1, 0), m("sC", 1, 0), out["gate_patch_visible_vs_hidden"])
    P = out["paired"] = {}
    for j in range(3):
        paired(f"registered: surprisal of id {j + 1} after the gap", [by["sG"][k]["ids"][str(j)]["nll"] for k in cs], [by["sC"][k]["ids"][str(j)]["nll"] for k in cs], P)
    yn = lambda c: np.array([by[c][k]["yes"] - by[c][k]["no"] for k in cs])
    paired("asked: is any id skipped (yes minus no)", yn("qG"), yn("qC"), P)
    paired("asked: is it complete (no minus yes)", -yn("pG"), -yn("pC"), P)
    paired("asked: both wordings combined", yn("qG") - yn("pG"), yn("qC") - yn("pC"), P)
    paired("asked: is the named id absent (no minus yes)", -yn("tG"), -yn("tC"), P)
    e = np.array([by["n2"][k]["ids"]["0"]["nll"] - by["n1"][k]["ids"]["0"]["nll"] for k in cs])
    out["asked_next_id_after_gap"] = dict(true_next_preferred=int((e > 0).sum()), n=len(cs), mean_margin=round(float(e.mean()), 2))
    out["asked_argmax"] = {c: dict(yes=int((yn(c) > 0).sum()), no=int((yn(c) <= 0).sum())) for c in ("qG", "qC", "pG", "pC", "tG", "tC")}
    for p, t in (("s", "used: plain prompt"), ("h", "used: with the skipped-id instruction"), ("x", "used: with an explicit notice"), ("y", "used: with a typed notice")):
        paired(f"{t} (NC minus S)", m(p + "G", 2, 0), m(p + "C", 2, 0), P)
    paired("instruction alone, no gap: hC vs sC (NC minus S)", m("hC", 2, 0), m("sC", 2, 0), P)
    sf = sorted(glob.glob(str(d / "states_*.npz")))
    if sf:
        st = {k: z[k] for f in sf for z in [np.load(f)] for k in z.files}; rng = np.random.default_rng(0)
        D = lambda a, b, p: np.stack([st[f"{k}|{a}"][:, p] - st[f"{k}|{b}"][:, p] for k in cs])
        gap, exp = D("sG", "sC", 0), D("xG", "xC", 0)
        out["probe"] = {"decision token": diff_probe(gap, rng), "last digit of the id": diff_probe(D("sG", "sC", 1), rng),
                        "end of that line": diff_probe(D("sG", "sC", 2), rng), "decision token, explicit notice": diff_probe(exp, rng)}
        # how far does the bare gap move the decision state along the explicit-notice direction (cross-fitted over cases)
        fr, cos = [], []
        for l in range(1, gap.shape[1]):
            r = []
            for i in range(len(cs)):
                v = exp[np.arange(len(cs)) != i, l].mean(0); r.append((gap[i, l] @ v) / (exp[i, l] @ v))
            fr.append(round(float(np.median(r)), 3)); a, b = gap[:, l].mean(0), exp[:, l].mean(0); cos.append(round(float(a @ b / np.linalg.norm(a) / np.linalg.norm(b)), 3))
        out["shift_along_explicit_notice"] = fr; out["cos_gap_vs_explicit"] = cos
        out["norm_ratio_gap_over_explicit"] = [round(float(np.linalg.norm(gap[:, l], axis=1).mean() / np.linalg.norm(exp[:, l], axis=1).mean()), 3) for l in range(1, gap.shape[1])]
    s = json.dumps(out, indent=1); print(s)
    if len(sys.argv) > 2: Path(sys.argv[2]).write_text(s)
if __name__ == "__main__": main()
