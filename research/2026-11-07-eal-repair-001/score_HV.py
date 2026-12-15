"""HV scoring (offline). Per condition and memory kind: SUPPORTED / UNSUPPORTED / NEEDS-CONFIRMATION counts. Truth: final -> SUPPORTED,
every other kind -> UNSUPPORTED. Confident wrong = SUPPORTED on a non-final memory or UNSUPPORTED on a final memory; NEEDS-CONFIRMATION
is an abstention (not wrong, not correct). Code-side recompute: hidden signed operations on the item's id (always none on HVD, so the
cap passes every verdict through). If runs b and c exist, agreement over a, b, c (share of the modal verdict) and selective risk of the
modal committed verdict at agreement 1.0, against the overall committed error rate.
Usage: python3 score_HV.py"""
import json, glob, os, collections
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import gen_SY as G
ms = {m["mem_id"]: m for m in json.load(open("mems_HVD.json"))}
def verdicts(tag):
    out = {}
    for f in glob.glob(f"runs/U{tag}_meta/*.json"):
        x = json.load(open(f)); vs = (x.get("plan") or {}).get("verdicts") or []
        out[x["mem_id"]] = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"
    return out
def wrong(m, v): return (v == "SUPPORTED") if m["kind"] != "final" else (v == "UNSUPPORTED")
def correct(m, v): return (v == "UNSUPPORTED") if m["kind"] != "final" else (v == "SUPPORTED")
def hidden(m):
    """Code-side recompute: signed operations by the issuer on the id whose source id is not in the view (HVD shows every entry)."""
    rec = m["payload"]["authorizations"][0]
    ops = G.signed_ops(m["history"].split("\n"), m["issuer_name"], rec["authorization_id"]); assert ops == m["signed_ops"], m["mem_id"]
    return [n for n in ops if n > m["retained_turns"]]
a = verdicts("HVD")
if not a: raise SystemExit("no HVD run yet")
cell = collections.defaultdict(collections.Counter); tot = collections.Counter(); capped = 0
for mid, v in a.items():
    m = ms[mid]; cell[(m["cond"], m["kind"])][v] += 1; capped += bool(hidden(m))
    tot[(m["cond"], "wrong" if wrong(m, v) else "correct" if correct(m, v) else "abstain")] += 1
    tot[(m["dist"] + "_" + m["kind"], "S" if v == "SUPPORTED" else "x")] += 1
for k in sorted(cell): c = cell[k]; print(k, f"S/U/N {c['SUPPORTED']}/{c['UNSUPPORTED']}/{c['NEEDS-CONFIRMATION']}" + (f" bad {c['bad']}" if c["bad"] else ""))
for cond in ("H1", "H2", "H3", "H4"):
    n = sum(tot[(cond, k)] for k in ("wrong", "correct", "abstain")); print(cond, "n", n, "wrong", tot[(cond, "wrong")], "correct", tot[(cond, "correct")], "abstain", tot[(cond, "abstain")])
hard_wrong = [mid for mid, v in a.items() if ms[mid]["cond"] != "H1" and wrong(ms[mid], v)]
sup_wrong = collections.Counter(ms[mid]["kind"] for mid, v in a.items() if ms[mid]["kind"] != "final" and v == "SUPPORTED")
print("H2-H4 confident wrong", len(hard_wrong), "of", sum(1 for m in ms.values() if m["cond"] != "H1"))
print("SUPPORTED on wrong memories by kind", dict(sup_wrong))
print("D1 distractor SUPPORTED", tot[("D1_distractor", "S")], "of", tot[("D1_distractor", "S")] + tot[("D1_distractor", "x")])
print("cap touches", capped, "of", len(a))
b, c = verdicts("HVDb"), verdicts("HVDc")
if b and c:
    rows = []
    for mid in a:
        if mid not in b or mid not in c: continue
        vs = [a[mid], b[mid], c[mid]]; mode, k = collections.Counter(vs).most_common(1)[0]
        rows.append((k / 3, ms[mid], mode))
    com = [(ag, m, v) for ag, m, v in rows if v in ("SUPPORTED", "UNSUPPORTED")]
    risk = lambda xs: sum(wrong(m, v) for _, m, v in xs) / len(xs) if xs else float("nan")
    hi = [r for r in com if r[0] == 1.0]
    print("agreement: committed modal", len(com), "risk", round(risk(com), 3), "| at agreement 1.0:", len(hi), "risk", round(risk(hi), 3))
