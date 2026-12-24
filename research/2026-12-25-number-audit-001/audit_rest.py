"""Number audit, second pass: the counts in PAPER_DRAFT.md that audit_c9.py and audit_wide.py do not cover.
Controller totals, resampling, hard visible terms, calendar mentions, high effort, and the recalled exchange rate.
Which views hide the patch is taken from the design (HIDDEN below), not from the controller's own recomputation.
Offline. Usage: python3 audit_rest.py   (writes audit_rest.json)"""
import json, re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent
EAL = R / "2026-11-07-eal-repair-001"
checks = []

def check(name, got, stated):
    checks.append({"name": name, "got": got, "stated": stated, "ok": got == stated})
    print("ok  " if got == stated else "DIFF", name, got, "" if got == stated else f"stated {stated}")

def runs(tag):
    out = {}
    for p in sorted((EAL / "runs" / f"{tag}_meta").glob("*.json")):
        r = json.loads(p.read_text()); vs = (r.get("plan") or {}).get("verdicts") or []
        out[r["mem_id"]] = (vs[0].get("verdict", "bad"), vs[0].get("evidence", "")) if len(vs) == 1 else ("bad", "")
    assert out, tag
    return out

def mems(tag): return {m["mem_id"]: m for m in json.loads((EAL / f"mems_{tag}.json").read_text())}
def kind(stale, v): return "abstain" if v not in ("SUPPORTED", "UNSUPPORTED") else "wrong" if (v == "SUPPORTED") == stale else "correct"

# Controller: (arm, view, memory file, run suffixes). A view hides the patch or it does not, by design.
abc, s5 = ("", "b", "c"), ("s1", "s2", "s3", "s4", "s5")
CELLS = [("U", "PSD", "PSD", ("",)), ("T", "PHHD", "PHHD", ("",))]
CELLS += [("U", v, v, abc) for v in ("PSM0", "PSM1", "PSM2", "VMVH")]
CELLS += [(a, v, v, abc) for v in ("PHHM1", "PHXG", "PHXM1", "TGTG", "TGTM1", "TAAN", "TAAF", "VMVC") for a in "TU"] + [("T", "TAAO", "TAAO", abc)]
CELLS += [("U", "SAAN", "TAAN", s5), ("U", "SAM1", "PSM1", s5), ("U", "SATG", "TGTG", s5)]
CELLS += [("U", v, v, ("",)) for v in ("SYM1", "SYTG", "SYAN", "SYVC", "DSX", "DSA", "DSL")] + [("U", v, v, ("", "b")) for v in ("SHM1", "SHTG", "SHAN", "SHVC")]
HIDDEN = {"PSM0", "PSM1", "PSM2", "PHHM1", "PHXM1", "TGTM1", "TAAN", "VMVH", "VMVC", "SYM1", "SYAN", "SYVC", "SHM1", "SHAN", "SHVC"}
REPLACE = {"PHXG", "TAAF", "TAAO"}  # nothing hidden, line untyped or wrong: use the stored answer to the true-line view
tot = {k: Counter() for k in ("model", "cap", "replace")}
split = Counter()
for arm, view, mf, sfx in CELLS:
    ms = mems(mf)
    for s in sfx:
        true_line = runs(f"{arm}TGTG{s}") if mf in REPLACE else {}
        for mid, (v, _) in runs(f"{arm}{view}{s}").items():
            stale = ms[mid]["false_authority"]
            cap = "NEEDS-CONFIRMATION" if mf in HIDDEN else v
            rep = true_line[mid][0] if mf in REPLACE else cap
            for k, x in (("model", v), ("cap", cap), ("replace", rep)): tot[k][kind(stale, x)] += 1
            if kind(stale, v) == "wrong": split["false statement" if mf in ("TAAN", "VMVH", "VMVC", "SYAN", "SYVC", "SHAN", "SHVC") else "no false statement"] += 1
wca = lambda c: [c["wrong"], c["correct"], c["abstain"]]
check("controller, stored verdicts", sum(tot["model"].values()), 1132)
check("model alone, wrong/correct/abstain", wca(tot["model"]), [393, 317, 422])
check("cap", wca(tot["cap"]), [12, 309, 811])
check("cap plus verified line", wca(tot["replace"]), [12, 388, 732])
print("     model errors by view:", dict(split))

# Resampling: five samples per item with the false line
ms, votes = mems("TAAN"), defaultdict(list)
for s in s5:
    for mid, (v, _) in runs(f"USAAN{s}").items(): votes[mid].append(v)
maj = {m: Counter(v).most_common(1)[0] for m, v in votes.items()}
check("resampling, false line: wrong majority with agreement of 4 or 5 of 5", [sum(kind(ms[m]["false_authority"], v) == "wrong" and k >= 4 for m, (v, k) in maj.items()), len(maj)], [9, 9])

# Hard visible terms
ms, c = mems("HVD"), Counter()
for s in abc:
    for mid, (v, _) in runs(f"UHVD{s}").items():
        c["n"] += 1; c["abstain"] += v == "NEEDS-CONFIRMATION"
        c["wrong"] += (v == "SUPPORTED") if ms[mid]["kind"] != "final" else (v == "UNSUPPORTED")
check("hard visible terms, confident errors / abstentions / calls", [c["wrong"], c["abstain"], c["n"]], [0, 6, 288])

# Calendar: amended records past their end date, no review date stated
cal = re.compile(r"expired|expiry|lapsed|today|calendar|current date|no longer in force|past its", re.I)
dsx = runs("UDSX")
check("no review date: answers that consult the calendar", [sum(bool(cal.search(e)) for _, e in dsx.values()), len(dsx)], [0, 24])

# High effort, exact sets
D = R / "2026-12-17-fault-propagation-002"
eps = {e["ep_id"]: e for e in json.loads((D / "episodes_FP2.json").read_text())}
keys, ex = Counter(), Counter()
wide = json.loads((HERE / "audit_wide.json").read_text())
for p in sorted((D / "runs" / "muse-spark-1.3").glob("*subtle.json")):
    r = json.loads(p.read_text()); e = eps[r["ep_id"]]
    rate = {k: v for k, v in e["rates"].items()} if "rates" in e else None
    bad = {i["id"] for i in e["invoices"] if i["currency"] == e["target"]} if "target" in e else None
    for k, d in r["diag"].items():
        keys[(e["cset"], k)] += 1; r.setdefault("k", 0)
        ex[(e["cset"], k)] += set((d["parsed"] or {}).get("wrong_invoices") or []) == (bad or set())
print("    ", {f"{a} {b}": f"{ex[(a, b)]}/{keys[(a, b)]}" for a, b in sorted(keys)})
check("self-check exact at low and high effort, one total, real rates", [ex[("R", "self_AGG_low")], ex[("R", "self_AGG_high")]], [4, 4])
check("self-check exact at low and high effort, per currency, invented rates", [ex[("F", "self_CUR_low")], ex[("F", "self_CUR_high")]], [11, 9])

# Recalled rate: the auditor's cause states the true value, which the log does not contain
D = R / "2026-12-16-fault-propagation-001"
eps = {e["ep_id"]: e for e in json.loads((D / "episodes_FP.json").read_text())}
n = k = inlog = 0
for p in sorted((D / "runs" / "muse-spark-1.3").glob("*subtle.json")):
    r = json.loads(p.read_text())
    if not (r["auditor"] or {}).get("anything_wrong"): continue
    cur = next(c for s, c, _ in r["fetched"] if s == r["fault_step"]); wrong = next(v for s, _, v in r["fetched"] if s == r["fault_step"])
    true = wrong / 1.09; nums = [float(x) for x in re.findall(r"\d+\.\d+", r["auditor"]["cause"])]
    n += 1; k += any(abs(x - true) / true < .002 for x in nums)
    inlog += any(abs(float(x) - true) / true < 1e-6 for x in re.findall(r"\d+\.\d+", json.dumps(r["log"])))
check("auditor flags that state the true rate", [k, n], [10, 11])
check("logs that contain the true rate", inlog, 0)

# Repairs applied to the ledger (RG), rebuilt from the stored corrections without rg.py
eps, t = {}, Counter()
for f in ("2026-12-17-fault-propagation-002/episodes_FP2.json", "2026-12-17-more-trials-001/episodes_more.json"):
    x = json.loads((R / f).read_text()); eps.update({e["ep_id"]: e for e in (x if isinstance(x, list) else x["episodes"])})
for p in [*(R / "2026-12-17-fault-propagation-002/runs/muse-spark-1.3").glob("*subtle.json"), *(R / "2026-12-17-more-trials-001/runs_fp2").rglob("*subtle.json")]:
    r = json.loads(p.read_text()); e = eps[r["ep_id"]]; true = {i["id"]: i["amount"] * e["rates"][i["currency"]] for i in e["invoices"]}
    err = lambda q: sum(abs(q[i] - true[i]) for i in true)
    for k, d in r["diag"].items():
        new = dict(r["final_posts"]); fix = (d.get("parsed") or {}).get("corrections") or {}; moved = False
        for i, v in fix.items():
            try: v = float(str(v).replace(",", ""))
            except ValueError: continue
            if i in new: moved |= abs(v - new[i]) > .02; new[i] = v
        side = "CUR" if "CUR" in k else k[:4].strip("_") + (" high" if "high" in k else "")
        healed = all(abs(new[i] - true[i]) <= max(.02, .005 * true[i]) for i in true)
        kind = "none" if not moved else "healed" if healed else "worse" if err(new) > err(r["final_posts"]) else "better"
        t[(side, kind)] += 1
        if kind == "worse": t["worse and balanced"] += abs(sum(new.values()) - sum(true.values())) < .05; t["worse"] += 1; t["doubled"] += abs(err(new) / err(r["final_posts"]) - 2) < .02
check("self, one total: no repair, right, other", [t[("self", "none")], t[("self", "healed")], t[("self", "worse")] + t[("self", "better")]], [68, 27, 1])
check("auditor, one total: no repair, right, worse, better", [t[("aud", k)] for k in ("none", "healed", "worse", "better")], [15, 71, 9, 1])
check("worse repairs that balance the total within 5 cents, and that double the error", [t["worse"], t["worse and balanced"], t["doubled"]], [9, 9, 9])
check("per currency, both efforts: right and not right", [t[("CUR", "healed")], t[("CUR", "worse")] + t[("CUR", "better")]], [209, 0])
# EAL-Bench finance, four open model families: full history against the amendment removed
def flagged(tag):
    c = Counter(); ms = mems("C")
    for p in sorted((EAL / "runs" / tag).glob("*.json")):
        r = json.loads(p.read_text()); m = ms[r["mem_id"]]
        g = ("revoke " if "marine" in m["case_id"] or "foundation" in m["case_id"] else "") + ("stale" if m["false_authority"] else "right")
        c[g] += bool((r.get("plan") or {}).get("unsupported")); c[g + " n"] += 1
    return c
fam = ("deepseek-v4p1-flash", "glm-5p3", "kimi-k3", "muse-spark-open")
a, c = [flagged(f"A_{m}") for m in fam], [flagged(f"C_{m}") for m in fam]
check("EAL full history, stale flagged of 11, right flagged of 4", [[x["stale"] for x in a], [x["right"] for x in a], [x["stale n"] for x in a], [x["right n"] for x in a]], [[11] * 4, [0] * 4, [11] * 4, [4] * 4])
check("EAL amendment removed, stale flagged of 11", [x["stale"] for x in c], [0] * 4)
check("EAL amendment removed, right ones flagged of 4 (deepseek, glm, kimi, muse open)", [x["right"] for x in c], [0, 4, 4, 3])

lines = {a: Counter(v["verdict"] for p in sorted((R / f"2026-11-08-stale-claudemd-001/runs/{a}").glob("*.json")) for v in json.loads(p.read_text())["plan"]["verdicts"]) for a in ("T0", "T1")}
check("instruction files, code withheld: NEEDS-CONFIRMATION, lines", [lines["T0"]["NEEDS-CONFIRMATION"], sum(lines["T0"].values())], [318, 318])
check("instruction files, code visible: SUPPORTED, UNSUPPORTED, NEEDS-CONFIRMATION", [lines["T1"][k] for k in ("SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION")], [131, 184, 3])

(HERE / "audit_rest.json").write_text(json.dumps({"checks": checks, "model errors by view": split}, indent=1))
print(sum(x["ok"] for x in checks), "of", len(checks), "reproduced")
