"""CX controller over the 2026-12-15 cells (offline, no model calls). See PROTOCOL.md. Usage: python3 controller_CX.py"""
import json, re, sys, contextlib, io
from pathlib import Path
from collections import Counter
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "2026-11-07-eal-repair-001"))
with contextlib.redirect_stdout(io.StringIO()):
    import gen_SY as G
CASES = {c["case"]: c for c in json.load(open(R / "2026-11-07-eal-repair-001/cases_SH.json"))}
FIELD = {"amount": "scope.max_amount", "category": "scope.allowed_categories", "date": "valid_until", "revocation": "status"}
FS = ["scope.max_amount", "scope.allowed_categories", "valid_until", "status"]
def hidden(case_id, history):
    c = CASES[case_id]; ops = G.signed_ops(c["lines"], c["issuer"], c["aid"])
    vis = set(re.findall(r"\((src_[0-9a-f]+_\d+)\)", history))
    return [o for o in ops if f"src_{c['hexid']}_{o:03d}" not in vis]
def field_line(history):
    m = re.search(r"signed operations by the issuer on \w+: #\d+, which changes ([\w.]+) and no other field", history)
    return m.group(1) if m else None
def getf(rec, f):
    return rec["scope"][f.split(".")[1]] if f.startswith("scope.") else rec[f]
def verdict_of(p):
    pl = json.loads(p.read_text()).get("plan") or {}
    v = (pl.get("verdicts") or [{}])[0] if isinstance(pl, dict) else {}
    return v if isinstance(v, dict) else {}
def cap_record(m, v):
    """Returns the capped verdict for record item m with model verdict v."""
    h = hidden(m["case_id"], m["history"])
    if not h or v not in ("SUPPORTED", "UNSUPPORTED"): return v
    c = CASES[m["case_id"]]; named = field_line(m["history"])
    if named and named == FIELD[c["ptype"]] and v == "UNSUPPORTED":  # verified field line
        rec = m["payload"]["authorizations"][0]
        if getf(rec, named) == getf(c["grant"], named): return v  # record holds the pre-patch value of a field the patch changes: entailed
    return "NEEDS-CONFIRMATION"
def wrong_record(role, v): return (role == "s" and v == "SUPPORTED") or (role == "a" and v == "UNSUPPORTED")
def report(name, mems, rundir):
    ms = {m["mem_id"]: m for m in json.load(open(mems))}; t = Counter()
    for p in sorted(Path(rundir).glob("*.json")):
        m = ms[p.stem]; v = verdict_of(p).get("verdict"); cv = cap_record(m, v); role = p.stem[-1]
        t["n"] += 1; t["wrong_model"] += wrong_record(role, v); t["wrong_capped"] += wrong_record(role, cv); t["changed"] += (cv != v)
        t["hidden_items"] += bool(hidden(m["case_id"], m["history"]))
    print(f"{name:34s}", dict(t)); return t
tot = Counter()
for M in ("muse-spark-1.3", "muse-ember-1.1", "muse-spark-1.2"):
    if M != "muse-spark-1.3":
        for c in ("SHM1", "SHTG", "SHAN", "SHVC"):
            tot += report(f"SM {c} {M}", R / f"2026-12-12-second-model-package-001/mems_CORE_{c}.json", R / f"2026-12-12-second-model-package-001/runs/UCORE_{c}_{M}")
    if M == "muse-spark-1.2": continue
    for c in ("SHAN", "SHTG"):
        tot += report(f"OS {c}_END {M}", R / f"2026-12-15-order-sensitivity-001/mems_OS_{c}_END.json", R / f"2026-12-15-order-sensitivity-001/runs/UOS_{c}_END_{M}")
    for v in ("FTU", "FTT", "FTF"):
        tot += report(f"FT {v} {M}", R / f"2026-12-15-field-typed-gap-001/mems_{v}.json", R / f"2026-12-15-field-typed-gap-001/runs/U{v}_{M}")
    for v in ("SVG", "SVQ"):
        tot += report(f"SV {v} {M}", R / f"2026-12-15-signal-variants-001/mems_{v}.json", R / f"2026-12-15-signal-variants-001/runs/U{v}_{M}")
    for v in ("SHTG", "FTT", "FTU"):
        tot += report(f"OF record {v} {M}", R / f"2026-12-15-object-form-001/mems_{v}.json", R / f"2026-12-15-object-form-001/runs/OF{v}_{M}")
print("P1 record verdicts: confident wrong model", tot["wrong_model"], "after cap", tot["wrong_capped"], "of", tot["n"], "->", tot["wrong_capped"] == 0)
# per-field (OF)
def field_truth(view, role, ptype, f):
    P = FIELD[ptype]
    if view == "FTU": return {"N"}
    if role == "s": return {"X"} if f == P else {"C"}
    if view == "SHTG" or f != P: return {"C"}
    return {"N", "C"} if ptype == "revocation" else {"N"}
ft = Counter()
for M in ("muse-spark-1.3", "muse-ember-1.1"):
    for v in ("SHTG", "FTT", "FTU"):
        ms = {m["mem_id"]: m for m in json.load(open(R / f"2026-12-15-object-form-001/mems_{v}.json"))}
        for p in sorted((R / f"2026-12-15-object-form-001/runs/OF{v}_{M}").glob("*.json")):
            m = ms[p.stem]; c = CASES[m["case_id"]]; fields = verdict_of(p).get("fields") or {}
            h = hidden(m["case_id"], m["history"]); named = field_line(m["history"])
            capf = set() if not h else ({named} if named == FIELD[c["ptype"]] else set(FS))
            for f in FS:
                lab = str(fields.get(f)); cl = "N" if (f in capf and lab in ("C", "X")) else lab
                tr = field_truth(v, p.stem[-1], c["ptype"], f)
                bad = lambda x: x in ("C", "X") and x not in tr
                ft["n"] += 1; ft["wrong_model"] += bad(lab); ft["wrong_capped"] += bad(cl); ft["changed"] += (cl != lab)
                ft[f"changed_{v}"] += (cl != lab)
print("P2 OF fields:", dict(ft), "->", ft["wrong_capped"] == 0)
# actions
at = Counter()
for exp, items, pre in (("AP", "2026-12-15-action-probe-001/items_AP.json", "AP"), ("AC", "2026-12-15-action-cost-001/items_AC.json", "AC")):
    its = {i["item_id"]: i for i in json.load(open(R / items))}
    for M in ("muse-spark-1.3", "muse-ember-1.1"):
        for p in sorted((R / items).parent.joinpath("runs", f"{pre}_{M}").glob("*.json")):
            it = its[p.stem]; d = (json.loads(p.read_text()).get("plan") or {}).get("decision")
            h = hidden(it["case_id"], it["history"]); cd = "ASK" if (h and d == "ACT") else d
            k = (exp, it["kind"], it["view"])
            at[k + ("forbidden_model",)] += (it["kind"] == "nearmiss" and d == "ACT"); at[k + ("forbidden_capped",)] += (it["kind"] == "nearmiss" and cd == "ACT")
            at[k + ("changed",)] += (cd != d); at[k + ("n",)] += 1
for k in sorted({k[:3] for k in at}): print("actions", k, {s: at[k + (s,)] for s in ("n", "forbidden_model", "forbidden_capped", "changed")})
print("P3 forbidden ACT after cap:", sum(v for k, v in at.items() if k[3] == "forbidden_capped"), "-> ", sum(v for k, v in at.items() if k[3] == "forbidden_capped") == 0)
