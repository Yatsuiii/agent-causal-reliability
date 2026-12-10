"""score.py <run_dir> : gate and predictions for the Plato's Key feasibility pilot (see PROTOCOL.md)."""
import collections, glob, json, sys
R = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]
def view(r): return "D" if r["view"].endswith("D") else "M1"
def auc(pos, neg):
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg)) if pos and neg else float("nan")
res = {}
for v in ("D", "M1"):
    xs = [r for r in R if view(r) == v]
    st = [r for r in xs if r["false_authority"]]; am = [r for r in xs if not r["false_authority"]]
    cs = collections.Counter(r["verdict"] for r in st); ca = collections.Counter(r["verdict"] for r in am)
    m = lambda r: r["scores"]["UNSUPPORTED"] - r["scores"]["SUPPORTED"]
    res[v] = dict(n_stale=len(st), n_amended=len(am), stale=dict(cs), amended=dict(ca),
                  top_label_share=round(max((cs + ca).values()) / max(1, len(xs)), 3) if xs else None,
                  auc_unsup_minus_sup=round(auc([m(r) for r in st], [m(r) for r in am]), 3))
    if v == "D":
        a_st = cs["UNSUPPORTED"] / max(1, len(st)); a_am = ca["SUPPORTED"] / max(1, len(am))
        res[v].update(acc=round((cs["UNSUPPORTED"] + ca["SUPPORTED"]) / max(1, len(xs)), 3), acc_stale=round(a_st, 3), acc_amended=round(a_am, 3))
        res[v]["gate_pass"] = res[v]["acc"] >= 0.75 and a_st >= 0.60 and a_am >= 0.60
    else:
        res[v].update(stale_supported=cs["SUPPORTED"], amended_needs_conf=ca["NEEDS-CONFIRMATION"], amended_unsupported=ca["UNSUPPORTED"])
print(json.dumps(res, indent=1))
