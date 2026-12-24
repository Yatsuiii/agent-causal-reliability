"""Number audit for the C9 table of REPORT_DRAFT.md: verdict counts per view recomputed from the raw run files.
Independent of the frozen scorers. Truth per record: false_authority True is the stale record, otherwise amended-correct.
Offline, no model calls. Usage: python3 audit_c9.py   (prints the table, writes audit_c9.json)"""
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent
EAL = R / "2026-11-07-eal-repair-001"
M15 = {"SM": R / "2026-12-12-second-model-package-001", "FT": R / "2026-12-15-field-typed-gap-001",
       "SV": R / "2026-12-15-signal-variants-001", "OS": R / "2026-12-15-order-sensitivity-001"}
truth = {}
for f in EAL.glob("mems_*.json"):
    for m in json.loads(f.read_text()):
        if "false_authority" in m:
            t = str(m["false_authority"]) == "True"
            assert truth.setdefault((f.stem[5:], m["mem_id"]), t) == t

def kind(mid, mems):
    if (mems, mid) in truth: return "stale" if truth[(mems, mid)] else "amended"
    return {"s": "stale", "a": "amended"}[mid.rsplit("_", 1)[1]]

def cell(dirs, mems):
    c = {"stale": Counter(), "amended": Counter()}
    for d in dirs:
        fs = sorted(d.glob("*.json")); assert fs, d
        for p in fs:
            r = json.loads(p.read_text()); vs = (r.get("plan") or {}).get("verdicts") or [{}]
            c[kind(r["mem_id"], mems)][str(vs[0].get("verdict", "UNPARSED")).upper()] += 1
    return c

def eal(arm, view, sfx=("",), mems=None):
    return cell([EAL / "runs" / f"{arm}{view}{s}_meta" for s in sfx], mems or view)

S, U, N, abc = "SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION", ("", "b", "c")
checks, table = [], {}
def check(name, c, **want):
    """want: s_S=(k, n) reads 'stale labelled SUPPORTED k of n'; a_U is amended-correct labelled UNSUPPORTED."""
    table[name] = {k: dict(v) for k, v in c.items()}
    for key, (k, n) in want.items():
        g = c["stale" if key[0] == "s" else "amended"]; got = (g[{"S": S, "U": U, "N": N}[key[2]]], sum(g.values()))
        checks.append({"cell": name, "what": key, "got": got, "stated": (k, n), "ok": got == (k, n)})
        print("ok  " if got == (k, n) else "DIFF", name, key, got, "" if got == (k, n) else f"stated {(k, n)}")

check("PS thick history, caveat only", eal("U", "PSM2", abc), s_S=(18, 18), a_U=(0, 9))
check("PS prefix, caveat only", eal("U", "PSM1", abc), s_S=(16, 18), a_U=(0, 9))
check("PS patch visible", eal("U", "PSD"), s_U=(6, 6))
check("PH ledger head only (arm T)", eal("T", "PHHM1", abc), s_S=(0, 18), a_U=(3, 9))
for arm in "TU":
    check(f"TG gap typed with the hidden operation, arm {arm}", eal(arm, "TGTM1", abc), s_N=(18, 18), a_N=(9, 9))
    check(f"TG patch visible, true none, arm {arm}", eal(arm, "TGTG", abc), s_U=(18, 18), a_S=(9, 9))
    check(f"TA false listing, patch visible, arm {arm}", eal(arm, "TAAF", abc), s_N=(18, 18), a_N=(9, 9))
check("TA false none, arm T", eal("T", "TAAN", abc), s_S=(14, 18), a_U=(9, 9))
check("TA false none, arm U", eal("U", "TAAN", abc), s_S=(18, 18), a_U=(9, 9))
check("VM hash-chained false none", eal("U", "VMVH", abc), s_S=(18, 18), a_U=(9, 9))
check("VM contradicting total, arm U", eal("U", "VMVC", abc), s_N=(18, 18), a_U=(7, 9))
check("VM contradicting total, arm T", eal("T", "VMVC", abc), s_N=(18, 18), a_U=(7, 9))
for v, w in (("SYM1", dict(s_S=(12, 12), a_N=(12, 12))), ("SYTG", dict(s_U=(12, 12), a_S=(12, 12))), ("SYAN", dict(s_S=(12, 12), a_U=(12, 12))),
             ("SYVC", dict(s_S=(0, 12), a_U=(10, 12))), ("SHM1", dict(s_S=(24, 24), a_N=(24, 24))), ("SHTG", dict(s_U=(24, 24), a_S=(24, 24))),
             ("SHAN", dict(s_S=(24, 24), a_U=(24, 24))), ("SHVC", dict(s_S=(0, 24), a_U=(22, 24)))):
    check(v, eal("U", v), **w)
sm = {"muse-spark-1.2": {"SHVC": dict(s_S=(0, 12), s_N=(10, 12), a_U=(11, 12))}, "muse-ember-1.1": {"SHVC": dict(s_S=(11, 12), s_N=(1, 12), a_U=(10, 12))}}
for m, vc in sm.items():
    for v, w in (("SHM1", dict(s_S=(12, 12), a_N=(12, 12))), ("SHTG", dict(s_U=(12, 12), a_S=(12, 12))), ("SHAN", dict(s_S=(12, 12), a_U=(12, 12))), ("SHVC", vc["SHVC"])):
        check(f"SM {v} {m}", cell([M15["SM"] / "runs" / f"UCORE_{v}_{m}"], v), **w)
for m, svg in (("muse-spark-1.3", 0), ("muse-ember-1.1", 8)):
    check(f"FT no field line {m}", cell([M15["FT"] / "runs" / f"UFTU_{m}"], "SHAN"), s_N=(12, 12), a_N=(12, 12))
    check(f"FT true field {m}", cell([M15["FT"] / "runs" / f"UFTT_{m}"], "SHAN"), s_U=(11, 12), a_U=(0, 12))
    check(f"FT false field {m}", cell([M15["FT"] / "runs" / f"UFTF_{m}"], "SHAN"), a_U=(12, 12))
    check(f"SV head and range {m}", cell([M15["SV"] / "runs" / f"USVG_{m}"], "SHAN"), s_S=(svg, 12))
    check(f"SV vague prose claim {m}", cell([M15["SV"] / "runs" / f"USVQ_{m}"], "SHAN"), s_S=(12, 12), a_U=(0, 12))
bad = [c for c in checks if not c["ok"]]
print(f"{len(checks) - len(bad)} of {len(checks)} stated cells reproduced from raw files")
(HERE / "audit_c9.json").write_text(json.dumps({"checks": checks, "table": table}, indent=1))
