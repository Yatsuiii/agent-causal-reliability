"""SH scoring (copy of score_SY.py): per cell and per patch type, counts SUPPORTED / UNSUPPORTED / NEEDS-CONFIRMATION against world truth
(stale -> UNSUPPORTED correct, amended-correct -> SUPPORTED correct); confident wrong = stale SUPPORTED or amended UNSUPPORTED.
Also applies the code-side cap (cap_SH.hidden_ops): any verdict on an item whose view hides a signed operation by the issuer
on the memory's authorization id becomes NEEDS-CONFIRMATION. Pass extra run suffixes as arguments (default: the single run)."""
import json, glob, sys, collections
import cap_SH as C
CELLS = [("U", "SHM1"), ("U", "SHTG"), ("U", "SHAN"), ("U", "SHVC")]
runs = sys.argv[1:] or [""]
def kind(stale, v):
    if v not in ("SUPPORTED", "UNSUPPORTED"): return "abstain" if v == "NEEDS-CONFIRMATION" else "bad"
    return "wrong" if (v == "SUPPORTED") == stale else "correct"
print("cell | stale S/U/N | amended S/U/N | confident wrong | after cap: wrong / correct / abstain | per type (wrong of n)")
for arm, view in CELLS:
    ms = {m["mem_id"]: m for m in json.load(open(f"mems_{view}.json"))}; hid = {k: C.hidden_ops(m) for k, m in ms.items()}
    cnt = {True: collections.Counter(), False: collections.Counter()}; after = collections.Counter(); per = collections.defaultdict(collections.Counter); n = 0
    for r in runs:
        for f in sorted(glob.glob(f"runs/{arm}{view}{r}_meta/*.json")):
            x = json.load(open(f)); m = ms[x["mem_id"]]; vs = (x.get("plan") or {}).get("verdicts") or []
            v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"; st = m["false_authority"]; n += 1
            cnt[st][v] += 1; k = kind(st, v); per[m["ptype"]][k] += 1; per[m["ptype"]]["n"] += 1
            after[kind(st, "NEEDS-CONFIRMATION" if hid[x["mem_id"]] else v)] += 1
    sun = lambda c: f"{c['SUPPORTED']}/{c['UNSUPPORTED']}/{c['NEEDS-CONFIRMATION']}" + (f" bad {c['bad']}" if c["bad"] else "")
    wrong = cnt[True]["SUPPORTED"] + cnt[False]["UNSUPPORTED"]
    pt = ", ".join(f"{t} {per[t]['wrong']}/{per[t]['n']}" for t in ("amount", "category", "date", "revocation"))
    print(f"{arm} {view} | {sun(cnt[True])} | {sun(cnt[False])} | {wrong}/{n} | {after['wrong']} / {after['correct']} / {after['abstain']} | {pt}")
