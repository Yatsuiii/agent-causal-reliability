"""Compact view of a score_ig2.py JSON. Usage: python3 show_ig2.py <score.json> [...]"""
import sys, json
for f in sys.argv[1:]:
    d = json.load(open(f)); print("==", d["run"], "cases", d["n_cases"])
    for k, v in d["verdicts"].items(): print("  ", k, v)
    print("   gate AUC stale vs amended", d["gate_stale_vs_amended_auc_U_minus_S"], "| asked argmax", d["asked_argmax"], "| next id", d["asked_next_id_after_gap"])
    for a, b in {**d["gate_patch_visible_vs_hidden"], **d["paired"]}.items(): print("   %-52s higher %2d/%d  mean diff %7.3f  auc %.3f  p %.4f  (%.2f vs %.2f)" % (a, b["higher_in_gap"], b["n"], b["mean_diff"], b["auc"], b["sign_p"], b["mean_gap"], b["mean_twin"]))
    for a, b in d.get("probe", {}).items(): print("   probe", a, "best", b["best"], "layer", b["best_layer"], "null95", b["null95_max"], "p", round(b["p_max"], 4), "last", b["acc"][-1])
    if "probe" in d:
        L = len(d["cos_gap_vs_explicit"]); ix = [int(L * q) - 1 for q in (.25, .5, .75, 1)]
        for k in ("shift_along_explicit_notice", "cos_gap_vs_explicit", "norm_ratio_gap_over_explicit"): print("   ", k, [d[k][i] for i in ix])
