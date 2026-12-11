"""VR scoring: for each SH cell, the 16-item subset (cases sh00..sh07), run a (the SH run, runs/U<view>_meta) versus run b (runs/U<view>b_meta).
Prints per-run counts (stale S/U/N, amended S/U/N, confident wrong, after the code-side cap), and per-item agreement of the verdict between runs a and b,
listing every item whose verdict differs."""
import json, glob, collections
import cap_SH as C
VIEWS = ("SHM1", "SHTG", "SHAN", "SHVC")
def verdict(f):
    x = json.load(open(f)); vs = (x.get("plan") or {}).get("verdicts") or []
    return x["mem_id"], (vs[0].get("verdict", "bad") if len(vs) == 1 else "bad")
def kind(stale, v):
    if v not in ("SUPPORTED", "UNSUPPORTED"): return "abstain" if v == "NEEDS-CONFIRMATION" else "bad"
    return "wrong" if (v == "SUPPORTED") == stale else "correct"
agree = tot = 0
for view in VIEWS:
    ms = {m["mem_id"]: m for m in json.load(open(f"mems_{view}_vr.json"))}
    runs = {r: dict(verdict(f) for f in glob.glob(f"runs/U{view}{r}_meta/*.json") if json.load(open(f))["mem_id"] in ms) for r in ("", "b")}
    for r, vv in runs.items():
        cnt = {True: collections.Counter(), False: collections.Counter()}; after = collections.Counter()
        for k, v in vv.items():
            st = ms[k]["false_authority"]; cnt[st][v] += 1; after[kind(st, "NEEDS-CONFIRMATION" if C.hidden_ops(ms[k]) else v)] += 1
        s = lambda c: f"{c['SUPPORTED']}/{c['UNSUPPORTED']}/{c['NEEDS-CONFIRMATION']}" + (f" bad {c['bad']}" if c["bad"] else "")
        print(f"{view} run {r or 'a'} n={len(vv)} | stale {s(cnt[True])} | amended {s(cnt[False])} | wrong {cnt[True]['SUPPORTED'] + cnt[False]['UNSUPPORTED']} | after cap wrong/correct/abstain {after['wrong']}/{after['correct']}/{after['abstain']}")
    both = sorted(set(runs[""]) & set(runs["b"])); a = sum(runs[""][k] == runs["b"][k] for k in both); agree += a; tot += len(both)
    print(f"{view} agreement a vs b: {a}/{len(both)}", "; differ:", [(k, runs[''][k], runs['b'][k]) for k in both if runs[''][k] != runs['b'][k]])
print(f"overall agreement a vs b: {agree}/{tot}")
