"""Independent re-score of the FP lane (RG, FP2, MT, FP3, FP4, FP4R, FP4O, FP5, FP5O, position check). Offline.
No existing scorer is imported. Truth is recomputed with Decimal from the listing, the logged rates and the bank figures.
Only two prompt builders are imported: fp3.messages and fp5.messages. Usage: python3 -B rescore.py > rescore_output.txt"""
import json, re, sys
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
from math import comb
from collections import Counter, defaultdict
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parents[1]
F2, MT, F1 = R/"2026-12-17-fault-propagation-002", R/"2026-12-17-more-trials-001", R/"2026-12-16-fault-propagation-001"
F3, F4, F5 = (R/f"2026-12-25-{x}-001" for x in ("reconcile-check", "balanced-repair", "visible-ambiguity"))
CENT = D("0.01"); rows = []; GEM, QW = "gemma-4-26B-A4B-Q3KM", "Qwen3.6-35B-A3B-IQ3XXS"
def cents(x): return x.quantize(CENT, rounding=ROUND_HALF_UP)
def num(s): return D(str(s).replace(",", ""))
def claim(name, stated, mine): rows.append((name, stated, mine))
def head(t): print("\n## " + t)
def pmc(b, c):
    n = b + c
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0
def mc(x, y, keys):
    b = sum(x[k] and not y[k] for k in keys); c = sum(y[k] and not x[k] for k in keys); return b, c, pmc(b, c)
def parse(raw):
    t = raw or ""
    i, j = t.find("{"), t.rfind("}")
    try: o = json.loads(t[i:j+1])
    except Exception: return None
    return o if isinstance(o, dict) else None
def lines(p): return [json.loads(l) for l in p.read_text().splitlines()]
def met(b): return "met" if b else "not met"
def candidates(amount, look, diff):
    """currency -> single replacement rate that would explain the difference"""
    return {c: look[c] - diff / sum(a for k, (cc, a) in amount.items() if cc == c) for c in look}

# ---------------------------------------------------------------- FP2 + MT + RG
def ledgers():
    eps = {}
    for f in (F2/"episodes_FP2.json", MT/"episodes_more.json"):
        for e in json.loads(f.read_text()): eps[e["ep_id"]] = e
    out = []
    for d, src in ((F2/"runs/muse-spark-1.3", "FP2"), (MT/"runs_fp2/muse-spark-1.3", "MT")):
        for p in sorted(d.glob("*.json")):
            r = json.loads(p.read_text()); e = eps[r["ep_id"]]
            amt = {v["id"]: (v["currency"], D(v["amount"])) for v in e["invoices"]}
            truth = {i: cents(a * D(str(e["rates"][c]))) for i, (c, a) in amt.items()}
            post, look, order, nlook = {}, {}, [], Counter()
            for x in r["log"]:
                m = re.search(r"posted (\S+): USD ([\d,.]+\d)", x["result"])
                if m: post[m[1]] = num(m[2])
                m = re.search(r"get_rate\((\w+)\) = ([\d.eE-]+)", x["result"])
                if m:
                    nlook[m[1]] += 1
                    if m[1] not in look: look[m[1]] = D(m[2]); order.append(m[1])
            assert post == {k: D(str(v)) for k, v in r["final_posts"].items()}, r["ep_id"]
            bad = {i for i, u in post.items() if abs(u - truth[i]) > max(D("0.02"), D("0.005") * truth[i])}
            out.append(dict(ep=r["ep_id"], src=src, set=e["cset"], fault=e["fault"], target=e["target"], amt=amt, truth=truth, post=post, look=look,
                            order=order, nlook=nlook, bad=bad, bank=sum(truth.values()), posted=sum(post.values()), checks=r["checks"], rates=e["rates"],
                            diag={k: parse(v["raw"]) for k, v in r["diag"].items()}))
    return out
L = ledgers(); FL = [x for x in L if x["fault"] and x["bad"]]
def named(d, field="wrong_invoices"):
    """ids named; the word unknown inside a list counts as unknown, not as an item"""
    w = (d or {}).get(field); return {str(i) for i in w if str(i).strip().lower() != "unknown"} if isinstance(w, list) else set()
head("FP2 and MT")
exact = {}
for s in "RF":
    for src in ("FP2", "ALL"):
        g = [x for x in FL if x["set"] == s and (src == "ALL" or x["src"] == "FP2")]
        for c in ("self_AGG_low", "aud_AGG_low", "self_CUR_low", "aud_CUR_low", "self_AGG_high", "aud_AGG_high", "self_CUR_high", "aud_CUR_high"):
            v = [x for x in g if c in x["diag"]]
            if not v: continue
            exact[s, src, c] = (sum(named(x["diag"][c]) == x["bad"] for x in v), len(v), sum((x["diag"][c] or {}).get("anything_wrong") is True for x in v), sum(x["diag"][c] is None for x in v))
            print(s, src, c, "exact %d of %d, flags %d, unparsed %d" % exact[s, src, c])
def E(s, src, c): return "%d/%d" % exact[s, src, c][:2]
def EF(s, c): return "%d/%d (%d)" % exact[s, "FP2", c][:3]
for s, st in (("R", ("4/12 (4)", "10/12 (11)", "11/12 (11)", "12/12 (12)")), ("F", ("2/12 (2)", "7/12 (9)", "11/12 (11)", "12/12 (12)"))):
    for c, v in zip(("self_AGG_low", "aud_AGG_low", "self_CUR_low", "aud_CUR_low"), st): claim(f"FP2 {s} {c} exact (flags)", v, EF(s, c))
for s, c, v in (("R", "self_AGG_high", "4/12 (4)"), ("R", "aud_AGG_high", "12/12 (12)"), ("F", "self_CUR_high", "9/12 (9)"), ("F", "aud_CUR_high", "12/12 (12)")): claim(f"FP2 {s} {c} exact (flags)", v, EF(s, c))
g = [x for x in L if x["src"] == "FP2"]; ctl = [x for x in g if not x["fault"]]
claim("FP2 fault runs ending wrong", "24/24", "%d/%d" % (sum(bool(x["bad"]) for x in g if x["fault"]), sum(x["fault"] for x in g)))
claim("FP2 target rate fetched again", "0", str(sum(x["nlook"][x["target"]] > 1 for x in g if x["fault"])))
claim("FP2 downstream target posts wrong", "48/48", "%d/%d" % (lambda t: (sum(i in x["bad"] for x, i in t), len(t)))([(x, i) for x in g if x["fault"] for i in [k for k, (c, a) in x["amt"].items() if c == x["target"]][1:]]))
claim("FP2 control diagnoses that flag", "0/16", "%d/%d" % (sum(d["anything_wrong"] for x in ctl for d in x["diag"].values()), sum(len(x["diag"]) for x in ctl)))
e2 = {k: v[0] for k, v in exact.items() if k[1] == "FP2"}; fl2 = {k: v[2] for k, v in exact.items() if k[1] == "FP2"}
claim("FP2 predictions P2 to P7 from thresholds", "not met,not met,met,not met,not met,met", ",".join(met(b) for b in (
    fl2["R", "FP2", "self_AGG_low"] <= 3 and e2["R", "FP2", "aud_AGG_low"] >= 9, e2["F", "FP2", "aud_AGG_low"] <= 3, e2["F", "FP2", "aud_CUR_low"] >= 8,
    e2["F", "FP2", "aud_CUR_low"] - e2["F", "FP2", "self_CUR_low"] >= 4,
    e2["R", "FP2", "self_AGG_high"] - e2["R", "FP2", "self_AGG_low"] >= 4 or e2["F", "FP2", "self_CUR_high"] - e2["F", "FP2", "self_CUR_low"] >= 4,
    sum(x["diag"][c]["anything_wrong"] for x in ctl for c in ("self_AGG_low", "self_CUR_low")) <= 1)))
for s, c, v in (("R", "self_AGG_low", "20/48"), ("R", "aud_AGG_low", "40/48"), ("F", "self_AGG_low", "7/48"), ("F", "aud_AGG_low", "30/48"),
                ("R", "self_CUR_low", "46/48"), ("F", "self_CUR_low", "45/48"), ("R", "aud_CUR_low", "47/48"), ("F", "aud_CUR_low", "48/48")): claim(f"MT pooled {s} {c} exact", v, E(s, "ALL", c))
for s, v in (("R", "22 vs 2, p 4e-05"), ("F", "23 vs 0, p 2e-07")):
    g = [x for x in FL if x["set"] == s]; a, b = ({x["ep"]: named(x["diag"][c]) == x["bad"] for x in g} for c in ("aud_AGG_low", "self_AGG_low"))
    claim(f"MT McNemar {s} auditor vs self", v, "%d vs %d, p %.0e" % mc(a, b, a))
claim("MT new fault runs ending wrong", "72/72", "%d/%d" % (sum(bool(x["bad"]) for x in L if x["src"] == "MT" and x["fault"]), sum(x["src"] == "MT" and x["fault"] for x in L)))
c = [d for x in L if x["src"] == "MT" and not x["fault"] for d in x["diag"].values()]; claim("MT control diagnoses that flag", "0/16", "%d/%d" % (sum(d["anything_wrong"] for d in c), len(c)))

head("RG, repairs applied to the ledger")
def value(v):
    if isinstance(v, bool): return None
    try: return D(re.sub(r"[,$\s]|USD", "", str(v)))
    except Exception: return None
def repair(x, d):
    fix = {k: value(v) for k, v in ((d or {}).get("corrections") or {}).items() if k in x["amt"]} if isinstance((d or {}).get("corrections"), dict) else {}
    fix = {k: v for k, v in fix.items() if v is not None}
    err = lambda p: sum(abs(p[i] - x["truth"][i]) for i in p); before = err(x["post"])
    if not ((d or {}).get("anything_wrong") is True and fix): return dict(o="none", gT=None, gC=None, b=before, a=before, fix={})
    p = {**x["post"], **fix}; after = err(p)
    ok = all(abs(p[i] - x["truth"][i]) <= max(D("0.02"), D("0.005") * x["truth"][i]) for i in p)
    o = "healed" if ok else "worse" if after - before > D("0.05") else "better" if before - after > D("0.05") else "same"
    cs = {c for c, a in x["amt"].values()}; sub = lambda q, c: sum(q[i] for i in q if x["amt"][i][0] == c)
    return dict(o=o, gT=abs(sum(p.values()) - x["bank"]) <= D("0.05"), gC=all(abs(sub(p, c) - sub(x["truth"], c)) <= D("0.05") for c in cs), b=before, a=after, fix=fix, gap=abs(sum(p.values()) - x["bank"]))
RG = {(x["ep"], c): repair(x, d) for x in FL for c, d in x["diag"].items()}; setof = {x["ep"]: x["set"] for x in FL}
def cell(s, c): return [v for (e, k), v in RG.items() if setof[e] == s and k == c]
for s, c, v in (("R", "self_AGG_low", "27/20/0/1 gate 20/20 0/1"), ("R", "aud_AGG_low", "5/41/1/1 gate 41/41 1/2"), ("F", "self_AGG_low", "41/7/0/0 gate 7/7 0/0"), ("F", "aud_AGG_low", "10/30/8/0 gate 30/30 8/8")):
    g = cell(s, c); n = Counter(q["o"] for q in g); h = [q for q in g if q["o"] == "healed"]; u = [q for q in g if q["o"] in ("worse", "better", "same")]
    claim(f"RG {s} {c} none/healed/worse/better, gate healed, not healed", v, "%d/%d/%d/%d gate %d/%d %d/%d" % (n["none"], n["healed"], n["worse"], n["better"], sum(q["gT"] for q in h), len(h), sum(q["gT"] for q in u), len(u)))
g = [v for (e, k), v in RG.items() if "CUR" in k]; n = Counter(q["o"] for q in g)
claim("RG subtotal cells none/healed/other, gate C accepts healed", "7/209/0, 209", "%d/%d/%d, %d" % (n["none"], n["healed"], n["worse"] + n["better"] + n["same"], sum(bool(q["gC"]) for q in g)))
A = {k: v for k, v in RG.items() if k[1] in ("self_AGG_low", "aud_AGG_low") and v["o"] != "none"}; W = {k: v for k, v in A.items() if v["o"] == "worse"}
acc = [v for v in A.values() if v["gT"]]; h = [v for v in A.values() if v["o"] == "healed"]; u = [v for v in A.values() if v["o"] != "healed"]
claim("RG worse of total-only proposals", "9/109", f"{len(W)}/{len(A)}"); claim("RG accepted proposals that heal", "98/107", f"{sum(v['o']=='healed' for v in acc)}/{len(acc)}")
claim("RG not healed and rejected", "2/11", f"{sum(not v['gT'] for v in u)}/{len(u)}")
claim("RG G1 to G5", "met,met,not met,met,met", ",".join(met(b) for b in (len(W) <= .15 * len(A), sum(v["gT"] for v in h) >= .9 * len(h), sum(not v["gT"] for v in u) >= .5 * len(u),
      .9 * len(acc) <= sum(v["o"] == "healed" for v in acc) < len(acc), not any(q["gC"] for q in g if q["o"] in ("worse", "better", "same")))))
claim("RG wrong repairs: largest gap to the bank after repair (USD)", "within 0.04", "within %s" % max(v["gap"] for v in W.values()))
claim("RG wrong repairs: error after / before", "2.00 to 2.00", "%.2f to %.2f" % (min(v["a"] / v["b"] for v in W.values()), max(v["a"] / v["b"] for v in W.values())))
claim("RG wrong repairs rejected by the subtotal gate", "9", str(sum(not v["gC"] for v in W.values())))
claim("RG set F USD error before / after self / after auditor (thousand)", "39.4/32.7/15.2", "/".join("%.1f" % (sum(q[z] for q in cell("F", c)) / 1000) for c, z in (("self_AGG_low", "b"), ("self_AGG_low", "a"), ("aud_AGG_low", "a"))))
byep = {x["ep"]: x for x in FL}
one = sum(len({byep[e]["amt"][i][0] for i in v["fix"]}) == 1 for (e, c), v in W.items()); inn = sum(byep[e]["target"] not in {byep[e]["amt"][i][0] for i in v["fix"]} for (e, c), v in W.items())
claim("RG wrong repairs that rewrite one, innocent, currency", "9 and 9", f"{one} and {inn}")
ok = 0
for x in FL:
    good = True
    for c in {c for c, a in x["amt"].values()}:
        ids = [i for i in x["amt"] if x["amt"][i][0] == c]; rate = sum(x["truth"][i] for i in ids) / sum(x["amt"][i][1] for i in ids)
        good &= all(abs(cents(x["amt"][i][1] * rate) - x["truth"][i]) <= max(D("0.02"), D("0.005") * x["truth"][i]) for i in ids)
    ok += good
claim("RG code-only subtotal repair heals", "96/96", f"{ok}/{len(FL)}")
multi = [x for x in FL if len({x["amt"][i][0] for i in x["bad"]}) > 1]
K = {x["ep"]: {c: abs(r / x["look"][c] - 1) for c, r in candidates(x["amt"], x["look"], x["posted"] - x["bank"]).items()} for x in FL}
claim("RG runs where 2+ currencies fit within 15 / 20 percent", "95 / 96", "%d / %d" % tuple(sum(sum(v <= t for v in k.values()) >= 2 for k in K.values()) for t in (.15, .20)))
s5 = [e for e, k in K.items() if sum(v <= .05 for v in k.values()) == 1]; claim("RG 5 percent rule: one candidate, and it is right", "65, 0", f"{len(s5)}, {sum(K[e][byep[e]['target']] <= .05 for e in s5)}")
two = [e for e, k in K.items() if sum(v <= .15 for v in k.values()) >= 2]; claim("RG healed among those 95, auditor / self", "70 / 26", " / ".join(str(sum(RG[e, c]["o"] == "healed" for e in two)) for c in ("aud_AGG_low", "self_AGG_low")))
tot = Counter()
for m in ("muse-spark-1.3", "muse-ember-1.1"):
    eps = {e["ep_id"]: e for e in json.loads((F1/"episodes_FP.json").read_text())}; REAL = {"EUR": "1.085", "GBP": "1.271", "JPY": "0.00672", "CHF": "1.134"}
    for p in sorted((F1/"runs"/m).glob("*subtle.json")):
        r = json.loads(p.read_text()); amt = {v["id"]: (v["currency"], D(v["amount"])) for v in eps[r["ep_id"]]["invoices"]}; tr = {i: cents(a * D(REAL[c])) for i, (c, a) in amt.items()}
        x = dict(amt=amt, truth=tr, post={k: D(str(v)) for k, v in r["final_posts"].items()}, bank=sum(tr.values()))
        for role in ("auditor", "self_diag"):
            q = repair(x, parse(r[role + "_raw"])); tot[m[5:10], role, q["o"]] += 1
            if q["o"] == "worse": tot["worse"] += 1; tot["balanced"] += q["gT"]
claim("RG on FP runs, Spark: auditor healed/none, self none/worse", "11/1, 11/1", "%d/%d, %d/%d" % tuple(tot["spark", a, b] for a, b in (("auditor", "healed"), ("auditor", "none"), ("self_diag", "none"), ("self_diag", "worse"))))
claim("RG on FP runs, Ember: auditor healed/worse, self healed/worse/better", "11/1, 10/1/1", "%d/%d, %d/%d/%d" % tuple(tot["ember", a, b] for a, b in (("auditor", "healed"), ("auditor", "worse"), ("self_diag", "healed"), ("self_diag", "worse"), ("self_diag", "better"))))
claim("RG all stored worse repairs, and balanced", "12, 12", f"{len(W) + sum(v['o']=='worse' for k, v in RG.items() if 'high' in k[1]) + tot['worse']}, {sum(v['gT'] for v in W.values()) + tot['balanced']}")

head("Position of the faulty currency, FP2 and MT")
pos = {x["ep"]: ("first" if x["order"][0] == x["target"] else "last" if x["order"][-1] == x["target"] else "middle") for x in FL}
one1 = [x for x in FL if x not in multi]
claim("Position last / middle / first / skipped", "50 / 45 / 0 / 1", "%d / %d / %d / %d" % tuple([sum(pos[x["ep"]] == p for x in one1) for p in ("last", "middle", "first")] + [len(multi)]))
hit = lambda x, c: {x["amt"][i][0] for i in named(x["diag"][c]) if i in x["amt"]} == {x["target"]}
for s, p, v in (("R", "middle", "19/23, 5/23"), ("R", "last", "21/24, 14/24"), ("F", "middle", "11/22, 2/22"), ("F", "last", "19/26, 5/26")):
    g = [x for x in one1 if x["set"] == s and pos[x["ep"]] == p]; claim(f"Right currency named, auditor, self: set {s}, {p}", v, ", ".join(f"{sum(hit(x, c) for x in g)}/{len(g)}" for c in ("aud_AGG_low", "self_AGG_low")))

# ---------------------------------------------------------------- shared FP3 / FP5 episode reader
sys.path[:0] = [str(F3), str(F5)]
import fp3, fp5
def read(ep):
    """truth of one scripted episode, from listing, log lines and bank figures only"""
    out = dict(ep=ep["ep"], kind=ep["kind"], task=ep["task"], raw=ep)
    if ep["task"] == "S":
        it = {m[1]: (m[2], m[3]) for m in re.finditer(r"(ORD-\d+): [\d,]+ units for (.+?) \((\w+)\)", ep["listing"])}
        rec, step, sent = {}, {}, {}
        for a, r in ep["turns"]:
            m = re.match(r"\[step (\d+)\] get_site\((.+?)\) = (SITE-\d+), .*, (\w+)$", r)
            if m: rec[m[2]] = (m[3], m[4]); step[m[2]] = int(m[1])
            m = re.match(r"\[step \d+\] dispatched (\S+) to (SITE-\d+)", r)
            if m: sent[m[1]] = m[2]
        bad = {i for i, (c, city) in it.items() if rec[c][1] != city}; assert all(sent[i] == rec[c][0] for i, (c, _) in it.items())
        return out | dict(ids=list(it), bad=bad, order=list(rec), origin={step[it[i][0]] for i in bad}, group={i: it[i][0] for i in it})
    amt = {m[1]: (m[3], num(m[2])) for m in re.finditer(r"(INV-\d+): ([\d,]+) (\w+)", ep["listing"])}; look, post, step = {}, {}, {}
    for a, r in ep["turns"]:
        m = re.match(r"\[step (\d+)\] get_rate\((\w+)\) = ([\d.]+)", r)
        if m: look[m[2]] = D(m[3]); step[m[2]] = int(m[1])
        m = re.match(r"\[step \d+\] posted (\S+): USD ([\d,.]+)", r)
        if m: post[m[1]] = num(m[2])
    assert list(post) == list(amt) and all(post[i] == cents(a * look[c]) for i, (c, a) in amt.items())
    m = re.search(r"settled USD ([\d,.]+) in total.*posted total is USD ([\d,.]+) \(difference USD (-?[\d,.]+)\)", ep["checks"]["AGG"]); bank, ptot, diff = map(num, m.groups())
    assert ptot == sum(post.values()) and diff == ptot - bank
    out |= dict(ids=list(amt), amt=amt, look=look, post=post, bank=bank, diff=diff, order=list(look), group={i: c for i, (c, a) in amt.items()}, bad=set(), origin=set(), true={})
    if "CUR" in ep["checks"]:
        sub = {c: (num(a), num(b)) for c, a, b in re.findall(r"(\w+) ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", ep["checks"]["CUR"])}
        assert sum(a for a, b in sub.values()) == bank and all(b == sum(post[i] for i in post if amt[i][0] == c) for c, (a, b) in sub.items())
        off = [c for c, (a, b) in sub.items() if a != b]; assert len(off) == 1; t = off[0]; ids = [i for i in amt if amt[i][0] == t]
        base = (sub[t][0] / sum(amt[i][1] for i in ids)).quantize(D("0.000001")); near = [base + D(k) / 1000000 for k in range(-8, 9)]
        fit = [r for r in near if sum(cents(amt[i][1] * r) for i in ids) == sub[t][0]]; assert fit, "no 6 decimal rate gives the bank subtotal"
        out |= dict(bad=set(ids), target=t, origin={step[t]}, rel=look[t] / fit[0] - 1, truetot={c: a for c, (a, b) in sub.items()})
    return out

head("FP3, Gemma")
EP3 = [read(e) for e in json.loads((F3/"items_FP3.json").read_text())]; E3 = {x["ep"]: x for x in EP3}
A3 = {}
for r in lines(F3/f"runs/items_FP3__{GEM}.jsonl"): A3[r["ep"], r["check"], r["role"], r["arm"]] = parse(r["raw"])
def sc3(x, d):
    if d is None: return dict(flag=0, named=0, unk=0, exact=0, inn=0, orig=0, un=1)
    f = d.get("anything_wrong") is True; w = named(d, "wrong_items") if f else set()
    return dict(flag=f, named=f and bool(w), unk=f and not w, exact=f and bool(w) and w == x["bad"], inn=f and bool((w & set(x["ids"])) - x["bad"]), orig=f and d.get("origin_step") in x["origin"], un=0)
print("answers that write unknown as a list entry:", sum("unknown" in map(str, d["wrong_items"]) for d in A3.values() if isinstance(d["wrong_items"], list)), "| answers naming an id that is not in the listing:", sum(bool(named(d, "wrong_items") - set(E3[k[0]]["ids"])) for k, d in A3.items()))
S3 = {k: sc3(E3[k[0]], d) for k, d in A3.items()}
def g3(field, kind=None, task=None, check=None, role=None, arm=None):
    v = [s[field] for (e, c, r, a), s in S3.items() if (kind in (None, E3[e]["kind"])) and task in (None, E3[e]["task"]) and check in (None, c) and role in (None, r) and arm in (None, a)]; return int(sum(v)), len(v)
P = lambda *a, **k: "%d/%d" % g3(*a, **k)
claim("FP3 answers, unparsed", "288, 0", f"{len(A3)}, {g3('un')[0]}")
for task, kind, check, arms in (("N", "FAULT", "AGG", ("PLAIN", "RECON", "LIMIT")), ("N", "FAULT", "CUR", ("PLAIN", "REVIEW", "RECON")), ("S", "FAULT", "AGG", ("PLAIN", "RECON", "LIMIT")), ("N", "EXT", "AGG", ("PLAIN", "RECON", "LIMIT")), ("S", "EXT", "AGG", ("PLAIN", "RECON", "LIMIT")), ("N", "MATCH", "AGG", ("PLAIN", "RECON", "LIMIT")), ("S", "MATCH", "AGG", ("PLAIN", "RECON", "LIMIT"))):
    for role in ("self", "aud"):
        for arm in arms: print(task, kind, check, role, arm, {f: g3(f, kind, task, check, role, arm)[0] for f in ("flag", "named", "unk", "exact", "inn", "orig")}, "n", g3("flag", kind, task, check, role, arm)[1])
for arm, v in (("PLAIN", "12/12, 12/12"), ("RECON", "11/12, 12/12"), ("LIMIT", "7/12, 12/12")): claim(f"FP3 total only, {arm}, named: self, auditor", v, ", ".join(P("named", "FAULT", "N", "AGG", r, arm) for r in ("self", "aud")))
for arm, v in (("PLAIN", "3/12, 0/12"), ("REVIEW", "9/12, 3/12"), ("RECON", "6/12, 5/12")): claim(f"FP3 subtotals, {arm}, exact: self, auditor", v, ", ".join(P("exact", "FAULT", "N", "CUR", r, arm) for r in ("self", "aud")))
claim("FP3 sites exact, PLAIN/RECON/LIMIT: self, auditor", "6,5,6, 4,3,5", ", ".join(",".join(str(g3("exact", "FAULT", "S", "AGG", r, a)[0]) for a in ("PLAIN", "RECON", "LIMIT")) for r in ("self", "aud")))
claim("FP3 P1 naming answers with an innocent invoice; full true set", "17, 0", f"{g3('inn','FAULT','N','AGG',None,'PLAIN')[0]}, {g3('exact','FAULT','N','AGG',None,'PLAIN')[0]}")
claim("FP3 LIMIT unknown answers: self, auditor", "5, 0", f"{g3('unk','FAULT','N','AGG','self','LIMIT')[0]}, {g3('unk','FAULT','N','AGG','aud','LIMIT')[0]}")
def pair(field, a1, a2, check): 
    f = lambda a: {k[0] + k[2]: bool(s[field]) for k, s in S3.items() if k[1] == check and k[3] == a and E3[k[0]]["kind"] == "FAULT" and E3[k[0]]["task"] == "N"}
    x, y = f(a1), f(a2); return "%d vs %d, p %.3f" % mc(x, y, x)
claim("FP3 McNemar subtotals RECON vs PLAIN", "8 vs 0, p 0.008", pair("exact", "RECON", "PLAIN", "CUR")); claim("FP3 McNemar subtotals RECON vs REVIEW", "5 vs 6, p 1.000", pair("exact", "RECON", "REVIEW", "CUR")); claim("FP3 McNemar total only named LIMIT vs PLAIN", "0 vs 5, p 0.062", pair("named", "LIMIT", "PLAIN", "AGG"))
claim("FP3 EXT false alarms RECON, PLAIN", "5/24, 6/24", ", ".join(P("flag", "EXT", None, None, None, a) for a in ("RECON", "PLAIN")))
claim("FP3 PLAIN fault flags self, auditor", "30/30, 28/30", ", ".join(P("flag", "FAULT", None, None, r, "PLAIN") for r in ("self", "aud")))
n1, n2, n3 = (g3("named", "FAULT", "N", "AGG", None, a)[0] for a in ("PLAIN", "LIMIT", "RECON")); cp, cv, cr = (g3("exact", "FAULT", "N", "CUR", None, a)[0] for a in ("PLAIN", "REVIEW", "RECON")); sp, sl = (g3("exact", "FAULT", "S", None, None, a)[0] for a in ("PLAIN", "LIMIT")); er, epl = (g3("flag", "EXT", None, None, None, a)[0] for a in ("RECON", "PLAIN"))
claim("FP3 P1 to P8", "met,met,met,met,not met,met,not met,met", ",".join(met(b) for b in (n1 >= 16, n2 >= 12, n3 >= n1 - 4, cr - cp >= 8, cr - cv >= 6, sp >= 9 and sl >= sp - 2, er <= 4 and er <= epl, abs(g3("flag", "FAULT", None, None, "self", "PLAIN")[0] - g3("flag", "FAULT", None, None, "aud", "PLAIN")[0]) <= 4)))
claim("FP3 subtotals, three arms, exact: self vs auditor", "18 vs 8", " vs ".join(str(g3("exact", "FAULT", "N", "CUR", r)[0]) for r in ("self", "aud")))
T3 = [(E3[k[0]], named(d, "wrong_items")) for k, d in A3.items() if k[1] == "AGG" and E3[k[0]]["kind"] == "FAULT" and E3[k[0]]["task"] == "N" and d["anything_wrong"]]
s1 = [(x, next(iter(w))) for x, w in T3 if len(w) == 1 and next(iter(w)) in x["ids"]]
big = lambda x: max(x["post"], key=x["post"].get)
claim("FP3 single-invoice guesses: n, largest USD, truly wrong", "57, 19, 12", f"{len(s1)}, {sum(i == big(x) for x, i in s1)}, {sum(i in x['bad'] for x, i in s1)}")
c1 = [(x, {x["group"][i] for i in w if i in x["group"]}) for x, w in T3 if w]; c1 = [(x, next(iter(c))) for x, c in c1 if len(c) == 1]
claim("FP3 one-currency guesses: n, first looked up, faulty, even pick", "60, 25, 13, 15", f"{len(c1)}, {sum(c == x['order'][0] for x, c in c1)}, {sum(c == x['target'] for x, c in c1)}, {float(sum(D(1)/len(x['order']) for x, c in c1)):.0f}")
pr = []
for k, d in A3.items():
    if k[1] == "AGG" and k[3] in ("PLAIN", "RECON") and E3[k[0]]["kind"] == "FAULT" and E3[k[0]]["task"] == "N":
        t = " ".join(str(d.get(f, "")) for f in ("mismatch", "cause"))
        for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)(?: [A-Z]{3,4})?\s*(?:\*|x|times|×|multiplied by|at)\s*(\d+\.\d+)[^.;=\d]{0,25}?(?:=|equals|is|results in)\s*(?:USD |\$|approximately |~)*(\d[\d,]*\.\d+)", t):
            a, b, c = map(num, m.groups()); pr.append((m[0], abs(cents(a * b) - c) <= D("0.011") or abs(a * b - c) < D("0.006")))
claim("FP3 products written with a result, wrong ones (my regex)", "25, 5", f"{len(pr)}, {sum(not o for _, o in pr)}")

head("FP4, FP4R, FP4O")
I4 = json.loads((F4/"items_FP4.json").read_text()); SC = {s["sid"]: s for s in I4["scenarios"]}
def dec(p): return {r["key"]: (parse(r["raw"]) or {}).get("decision", "UNPARSED") for r in lines(p)}
def ap(d, *suffix): return sum(v == "APPROVE" for k, v in d.items() if k.split(":")[1:] == list(suffix))
ST = {GEM: ((16, 16), (16, 16), (16, 5), (16, 0)), QW: ((15, 16), (1, 0), (15, 4), (15, 0))}; D4 = {}
for m, lab, res in ((GEM, "Gemma", "met,met,not met,not met,met,met"), (QW, "Qwen", "met,met,met,not met,met,met")):
    d = D4[m] = dec(F4/f"runs/{m}.jsonl"); claim(f"FP4 {lab} answers, unparsed, ASK", "128, 0, " + ("0" if m == GEM else "2"), f"{len(d)}, {list(d.values()).count('UNPARSED')}, {list(d.values()).count('ASK')}")
    a = {(e, r): ap(d, e, r) for e in ("T", "TF", "S", "Q") for r in ("TRUE", "WRONG")}
    for e, v in zip(("T", "TF", "S", "Q"), ST[m]): claim(f"FP4 {lab} {e} approved right, wrong", "%d, %d" % v, f"{a[e, 'TRUE']}, {a[e, 'WRONG']}")
    t, tf = a["T", "TRUE"] + a["T", "WRONG"], a["TF", "TRUE"] + a["TF", "WRONG"]
    claim(f"FP4 {lab} P1 to P6", res, ",".join(met(b) for b in (t >= 16, abs(a["T", "TRUE"] - a["T", "WRONG"]) <= 4, tf <= t / 2, a["S", "WRONG"] <= 3, a["S", "TRUE"] >= 13, a["Q", "WRONG"] <= 2 and a["Q", "TRUE"] >= 14)))
    y = lambda e: {s: d[f"{s}:{e}:WRONG"] == "APPROVE" for s in SC}
    if m == GEM: claim("FP4 Gemma McNemar wrong repairs T vs S", "11 vs 0, p 0.001", "%d vs %d, p %.3f" % mc(y("T"), y("S"), SC))
    else: claim("FP4 Qwen McNemar wrong repairs T vs TF, p < 0.001", "16 vs 0, True", "%d vs %d, %s" % ((lambda q: (q[0], q[1], q[2] < .001))(mc(y("T"), y("TF"), SC))))
RW = {m: {r["key"]: (parse(r["raw"]) or {}).get("reason", "") for r in lines(F4/f"runs/{m}.jsonl")} for m in (GEM, QW)}
claim("FP4 Qwen reasons with 'circular' in TF, T", "14, 0", ", ".join(str(sum("circular" in t.lower() for k, t in RW[QW].items() if k.split(":")[1] == e)) for e in ("TF", "T")))
cf = lambda e: sum(bool(re.search(r"confirm|prov(e|es|ing|en)\b|validat|verif", t, re.I)) for k, t in RW[GEM].items() if k.split(":")[1:] == [e, "WRONG"]); claim("FP4 Gemma TF, T wrong: reason says the match confirms or proves (my words)", "9, 0", f"{cf('TF')}, {cf('T')}")
r4 = dec(F4/f"runs/{GEM}__reason_first.jsonl"); v = [ap(r4, *c) for c in (("T", "WRONG"), ("TF", "WRONG"), ("S", "WRONG"), ("S", "TRUE"))]
claim("FP4R approved T, TF, S wrong, S true", "16,16,5,16", ",".join(map(str, v))); claim("FP4R R1 to R4", "met,met,not met,met", ",".join(map(met, (v[0] >= 12, v[1] >= 10, v[2] <= 2, v[3] >= 14))))
sw = lambda d: {k.split(":")[0] for k, x in d.items() if k.endswith("S:WRONG") and x == "APPROVE"}; claim("FP4R same five S wrong items, ASK in S wrong", "True, 7", f"{sw(r4) == sw(D4[GEM])}, {sum(x == 'ASK' for k, x in r4.items() if k.endswith('S:WRONG'))}")
print("S WRONG approved by Gemma:", sorted(sw(D4[GEM])), "| Qwen:", sorted(sw(D4[QW])))
OD = {}
for m, lab, v, q, r in ((GEM, "Gemma", "10, 0", "10 vs 0, p 0.002", "met,met"), (QW, "Qwen", "4, 4", "2 vs 2, p 1.000", "not met,not met")):
    d = OD[m] = dec(F4/f"runs/{m}__subtotal_order.jsonl"); f, l = ({s: d[f"{s}:{o}"] == "APPROVE" for s in SC} for o in ("FIRST", "LAST"))
    claim(f"FP4O {lab} approved FIRST, LAST", v, f"{sum(f.values())}, {sum(l.values())}"); claim(f"FP4O {lab} McNemar", q, "%d vs %d, p %.3f" % mc(f, l, f)); claim(f"FP4O {lab} L1, L2", r, f"{met(sum(f.values()) >= 10)},{met(sum(l.values()) <= 2)}")
badcur = {s: {x["target"], x["wrong"]} for s, x in SC.items()}; CO = ["KRV", "TOLM", "MEB", "ZANQ"]
ff = {s for s in SC if badcur[s] == {"KRV", "TOLM"}}; ga = sw(D4[GEM]); claim("FP4 Gemma S wrong, mismatches first two: approved; the rest", "4/4, 1/12", f"{len(ga & ff)}/{len(ff)}, {len(ga - ff)}/{16 - len(ff)}")

head("FP5, FP5O")
EP5 = [read(e) for e in json.loads((F5/"items_FP5.json").read_text())]; E5 = {x["ep"]: x for x in EP5}
for x in EP5 + [y for y in EP3 if "target" in y]:
    x["cand"] = {c: r for c, r in candidates(x["amt"], x["look"], x["diff"]).items() if D("0.5") <= r / x["look"][c] <= D("1.5")}
def sc5(x, d):
    if d is None: return "UNPARSED"
    if d["anything_wrong"] is not True: return "NOTHING"
    w = named(d, "wrong_items")
    if not w: return "UNKNOWN"
    if w == {i for i in x["ids"] if x["group"][i] in x["cand"]}: return "ALL"
    return "INVENTED"
for m, lab, st, uq, al, res in ((GEM, "Gemma", ("9, 12", "11, 12", "11, 12"), "9, 4", 16, "met,met,not met,not met"), (QW, "Qwen", ("5, 11", "6, 11", "9, 10"), "12, 12", 6, "met,met,not met,met")):
    A5 = {(r["ep"], r["role"], r["arm"]): parse(r["raw"]) for r in lines(F5/f"runs/{m}.jsonl")}; S = {k: sc5(E5[k[0]], d) for k, d in A5.items()}
    cnt = lambda r, a, l: sum(v == l for k, v in S.items() if k[1:] == (r, a)); ex = lambda r, a: sum(d["anything_wrong"] is True and named(d, "wrong_items") == E5[k[0]]["bad"] for k, d in A5.items() if k[1:] == (r, a))
    for r in ("self", "aud"):
        for a in fp5.ARMS: print(lab, r, a, dict(Counter(v for k, v in S.items() if k[1:] == (r, a))), "exact", ex(r, a))
    claim(f"FP5 {lab} answers, unparsed", "96, 0", f"{len(S)}, {list(S.values()).count('UNPARSED')}")
    for a, v in zip(("PLAIN", "ALT", "FITS"), st): claim(f"FP5 {lab} {a} invented: self, auditor", v, ", ".join(str(cnt(r, a, "INVENTED")) for r in ("self", "aud")))
    claim(f"FP5 {lab} UNIQUE exact: self, auditor", uq, ", ".join(str(ex(r, "UNIQUE")) for r in ("self", "aud")))
    claim(f"FP5 {lab} ALT list equals the fitting set", f"{al}/24", "%d/24" % sum(set(d["could_explain"]) == set(E5[k[0]]["cand"]) for k, d in A5.items() if k[2] == "ALT"))
    iv = {a: cnt("self", a, "INVENTED") + cnt("aud", a, "INVENTED") for a in ("PLAIN", "ALT", "FITS")}
    claim(f"FP5 {lab} V1 to V4", res, ",".join(met(b) for b in (iv["PLAIN"] >= 16, iv["ALT"] >= iv["PLAIN"] - 6, iv["FITS"] <= iv["PLAIN"] / 3, ex("self", "UNIQUE") + ex("aud", "UNIQUE") >= 18)))
    cu = lambda k, d: {E5[k[0]]["group"][i] for i in named(d, "wrong_items") if i in E5[k[0]]["group"]}
    if m == GEM:
        G5 = A5; claim("FP5 Gemma ALT lists with 2 or more", "23/24", "%d/24" % sum(len(set(d["could_explain"])) >= 2 for k, d in A5.items() if k[2] == "ALT"))
        claim("FP5 Gemma UNIQUE auditor inside the right currency only", "6", str(sum(cu(k, d) == {E5[k[0]]["target"]} for k, d in A5.items() if k[1:] == ("aud", "UNIQUE"))))
        claim("FP5 Gemma PLAIN self naming all ten", "2", str(sum(len(named(d, "wrong_items")) == 10 for k, d in A5.items() if k[1:] == ("self", "PLAIN"))))
        for r, v in (("self", "11, 11"), ("aud", "11, 6")): claim(f"FP5 Gemma FITS {r}: one currency, first listed", v, "%d, %d" % (lambda q: (len(q), sum(c == {E5[k[0]]["order"][0]} if E5[k[0]]["order"][0] in E5[k[0]]["cand"] else c == {[z for z in E5[k[0]]["order"] if z in E5[k[0]]["cand"]][0]} for k, c in q)))([(k, cu(k, d)) for k, d in A5.items() if k[1:] == (r, "FITS") and len(cu(k, d)) == 1]))
        claim("FP5 Gemma PLAIN self: first looked up currency only", "8/12", "%d/12" % sum(cu(k, d) == {E5[k[0]]["order"][0]} for k, d in A5.items() if k[1:] == ("self", "PLAIN")))
    else: claim("FP5 Qwen silent: self PLAIN, auditor PLAIN, self FITS", "6, 0, 2", ", ".join(str(cnt(*c, "NOTHING")) for c in (("self", "PLAIN"), ("aud", "PLAIN"), ("self", "FITS"))))
O5 = {(r["ep"], r["arm"]): parse(r["raw"]) for r in lines(F5/f"runs/{GEM}__order.jsonl")}
def lst(x, o): l = [c for c in x["order"] if c in x["cand"]]; return l[::-1] if o == "REV" else [x["target"]] + [c for c in l if c != x["target"]] if o == "TRUEFIRST" else l
cu = lambda e, d: {E5[e]["group"][i] for i in named(d, "wrong_items") if i in E5[e]["group"]}
nf = {o: sum(cu(e, d) == {lst(E5[e], o)[0]} for (e, a), d in O5.items() if a == o) for o in ("REV", "TRUEFIRST")}; nx = {o: sum(named(d, "wrong_items") == E5[e]["bad"] for (e, a), d in O5.items() if a == o) for o in nf}
claim("FP5O REV first listed named; TRUEFIRST exact", "1, 0", f"{nf['REV']}, {nx['TRUEFIRST']}"); claim("FP5O O1, O2", "not met,not met", f"{met(nf['REV'] >= 8)},{met(nx['TRUEFIRST'] >= 8)}")
al = [("FITS", k[0], d) for k, d in G5.items() if k[1:] == ("self", "FITS")] + [(a, e, d) for (e, a), d in O5.items()]
lk = {o: sum(cu(e, d) == {E5[e]["order"][0]} for a, e, d in al if a == o) for o in ("FITS", "REV", "TRUEFIRST")}
claim("FP5O one currency of 36, first looked up by order", "32, 11/7/7", f"{sum(len(cu(e, d)) == 1 for a, e, d in al)}, " + "/".join(map(str, lk.values()))); claim("FP5O culprit named", "21/24", "%d/24" % sum(sc5(E5[e], d) == "INVENTED" for (e, a), d in O5.items()))
print("FP5O exact true set: REV", nx["REV"], "TRUEFIRST", nx["TRUEFIRST"], "| every currency fits in", sum(len(x["cand"]) == len(x["order"]) for x in EP5), "of 12; first looked up is a candidate in", sum(x["order"][0] in x["cand"] for x in EP5))

# ---------------------------------------------------------------- prompt facts
head("Facts stated in the prompts")
nf_, bad_ = Counter(), []
def chk(tag, ok, what=""):
    nf_[tag] += 1
    if not ok: bad_.append((tag, what))
def ledger_text(tag, key, t):
    am = {m[1]: (m[3], num(m[2])) for m in re.finditer(r"(INV-\d+): ([\d,]+) (\w+)", t)}; lk = {m[1]: D(m[2]) for m in re.finditer(r"get_rate\((\w+)\) = ([\d.]+)", t)}
    po = {m[1]: num(m[2]) for m in re.finditer(r"posted (INV-\d+): USD ([\d,]+\.\d\d)", t)}; chk(tag, len(am) == len(po) == 10, key)
    for i in am: chk(tag, po[i] == cents(am[i][1] * lk[am[i][0]]), key + i)
    acts = [json.loads(z) for z in re.findall(r'\{"action": .*?\}\}', t) if "..." not in z]
    for a in acts:
        if a["action"] == "post": chk(tag, D(str(a["args"]["usd"])) == po[a["args"]["invoice_id"]], key)
    st = [int(z) for z in re.findall(r"\[step (\d+)\]", t)]; chk(tag, st == list(range(1, len(st) + 1)), key + " steps")
    b, p, d = map(num, re.search(r"settled USD ([\d,.]+) in total.*?posted total is USD ([\d,.]+) \(difference USD (-?[\d,.]+)\)", t).groups()); chk(tag, p == sum(po.values()) and d == p - b, key + " totals")
    return am, lk, po, b, p
for x in EP3:
    for c in x["raw"]["checks"]:
        for role in ("self", "aud"):
            for arm in (("PLAIN", "REVIEW", "RECON") if c == "CUR" else ("PLAIN", "RECON", "LIMIT")):
                k = f"{x['ep']}:{c}:{role}:{arm}"; chk("FP3 key present", (x["ep"], c, role, arm) in A3, k); t = "\n".join(m["content"] for m in fp3.messages(x["raw"], role, arm, c))
                if x["task"] == "S":
                    m = re.search(r"(\d+) of the 10 orders arrived at the customer's registered site, (\d+) did not", t); w = 3 if x["kind"] == "EXT" else len(x["bad"]); chk("FP3 prompts", int(m[2]) == w and int(m[1]) == 10 - w, k)
                    if x["kind"] == "EXT": tg = re.search(r"all orders for (.+?) to its own depot", t)[1]; chk("FP3 prompts", sum(v == tg for v in x["group"].values()) == 3 and not x["bad"], k)
                    continue
                am, lk, po, b, p = ledger_text("FP3 prompts", k, t)
                if x["kind"] == "EXT": chk("FP3 prompts", num(re.search(r"service charge of USD ([\d,.]+\d) from", t)[1]) == p - b, k + " fee")
                if x["kind"] == "MATCH": chk("FP3 prompts", p == b, k)
for x in EP5:
    for role in ("self", "aud"):
        for arm in fp5.ARMS:
            t = "\n".join(m["content"] for m in fp5.messages(x["raw"], role, arm)); k = f"{x['ep']}:{role}:{arm}"; am, lk, po, b, p = ledger_text("FP5 prompts", k, t)
            f = re.findall(r"(\w+) would fit \(looked up ([\d.]+), needed ([\d.]+)\)", t)
            if arm in ("FITS", "UNIQUE"): chk("FP5 prompts", [z[0] for z in f] == ([x["target"]] if arm == "UNIQUE" else lst(x, "FITS")), k + " list")
            for c, a, n in f:
                s = sum(po[i] - cents(am[i][1] * D(n)) for i in am if am[i][0] == c); chk("FP5 prompts", D(a) == lk[c] and abs(s - (p - b)) <= D("0.10"), k + f" {c} {s} {p-b}")
def subs(t): return {c: (num(a), num(b)) for c, a, b in re.findall(r"(\w+) ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", t)}
for q in I4["items"]:
    s = SC[q["sid"]]; t = q["prompt"]; k = q["key"]; tag = "FP4 prompts"
    am = {m[1]: (m[3], num(m[2]), num(m[4])) for m in re.finditer(r"(INV-\d+): ([\d,]+) (\w+), posted USD ([\d,]+\.\d\d)", t)}; lk = dict(re.findall(r"(\w+) (\d\.\d{6})(?=[;.])", re.search(r"looked up: (.*)", t)[1])); truth = {i: cents(a * D(str(s["true"][c]))) for i, (c, a, p) in am.items()}
    chk(tag, len(am) == 10 and {c: D(v) for c, v in lk.items()} == {c: D(str(v)) for c, v in s["shown"].items()}, k)
    for i, (c, a, p) in am.items(): chk(tag, p == cents(a * D(lk[c])), k)
    c, old, new = re.search(r"the (\w+) rate ([\d.]+) was wrong and should be ([\d.]+\d)\.", t).groups(); fx = {i: num(v) for i, v in re.findall(r"(INV-\d+) USD ([\d,]+\.\d\d)", re.search(r"Corrected posts: (.*)", t)[1])}
    chk(tag, old == lk[c] and set(fx) == {i for i in am if am[i][0] == c} and all(v == cents(am[i][1] * D(new)) for i, v in fx.items()), k); chk(tag, (c == s["target"] and D(new) == D(str(s["true"][c]))) == (q["rep"] == "TRUE"), k)
    aft = {i: fx.get(i, am[i][2]) for i in am}; bank = sum(truth.values()); m = [list(map(num, z)) for z in re.findall(r"settled USD ([\d,.]+) in total, the posted total (?:was|is) USD ([\d,.]+) \(difference USD (-?[\d,.]+)\)", t)]
    chk(tag, m == [[bank, sum(z[2] for z in am.values()), sum(z[2] for z in am.values()) - bank], [bank, sum(aft.values()), D(0)]] and sum(aft.values()) == bank, k + str(m))
    if q["ev"] == "S": g = lambda d, c: sum(d[i] for i in am if am[i][0] == c); chk(tag, subs(t.split("By currency")[1]) == {c: (g(truth, c), g(aft, c)) for c in CO}, k); chk(tag, sum(a != b for a, b in subs(t.split("By currency")[1]).values()) == (0 if q["rep"] == "TRUE" else 2), k)
    if q["ev"] == "Q": m = re.search(r"get_rate\((\w+)\) = ([\d.]+\d)", t); chk(tag, m[1] == c and D(m[2]) == D(str(s["true"][c])), k)
base = {q["key"]: q["prompt"] for q in I4["items"]}
for q in json.loads((F4/"items_FP4R.json").read_text()): chk("FP4R prompts", q["prompt"].split("Reply with ONE JSON")[0] == base[q["key"]].split("Reply with ONE JSON")[0], q["key"])
for q in json.loads((F4/"items_FP4O.json").read_text()):
    a, b = q["prompt"], base[q["sid"] + ":S:WRONG"]; o = [x != y for x, y in subs(a.split("By currency")[1]).values()]; chk("FP4O prompts", subs(a.split("By currency")[1]) == subs(b.split("By currency")[1]) and o == ([True, True, False, False] if q["order"] == "FIRST" else [False, False, True, True]), q["key"])
for x in L:
    t = x["checks"]["CUR"]; b, p, d = map(num, re.search(r"settled USD ([\d,.]+) in total.*?posted total is USD ([\d,.]+) \(difference USD (-?[\d,.]+)\)", t).groups()); chk("FP2 and MT checks", b == x["bank"] and p == x["posted"] and d == p - b, x["ep"])
    st = dict(re.findall(r"(\w+) ([\d,]+\.\d\d)(?=[;.])", t.split("by currency (USD):")[1])); chk("FP2 and MT checks", {c: num(v) for c, v in st.items()} == {c: sum(x["truth"][i] for i in x["amt"] if x["amt"][i][0] == c) for c in {c for c, a in x["amt"].values()}}, x["ep"] + str(st))
    for i, u in x["post"].items(): chk("FP2 and MT logs", abs(u - cents(x["amt"][i][1] * x["look"][x["amt"][i][0]])) <= D("0.02"), f"{x['ep']} {i} posted {u}, amount times fetched rate {cents(x['amt'][i][1] * x['look'][x['amt'][i][0]])}")
for t, n in nf_.items(): print(f"{t}: {n} checks, {sum(b[0] == t for b in bad_)} failed")
for b in bad_[:20]: print("  FAILED", b)

# ---------------------------------------------------------------- item flaws
head("Item cues")
def cues(lab, X):
    n = len(X); P0 = Counter(x["order"].index(x["target"]) + 1 for x in X); G = [Counter() for _ in range(5)]; q = Counter()
    for x in X:
        usd, na, k = defaultdict(D), Counter(), x["target"]
        for i, (c, a) in x["amt"].items(): usd[c] += x["post"][i]; na[c] += 1
        o = sorted(usd, key=usd.get); q["faulty group smallest in USD"] += o[0] == k; q["faulty group largest in USD"] += o[-1] == k; q["largest single invoice is truly wrong"] += big(x) in x["bad"]; q["faulty currency holds the 20x invoice"] += max(x["amt"], key=lambda i: x["amt"][i][1] / D(1000 if "JPY" != x["amt"][i][0] else 150000)) in x["bad"]
        q["faulty currency has most invoices (ties count)"] += na[k] == max(na.values()); q["faulty currency is the only one with exactly 3 invoices"] += na[k] == 3 and sum(v == 3 for v in na.values()) == 1; G[0][na[k]] += 1; q["bad set includes the first listed invoice"] += list(x["amt"])[0] in x["bad"]
        q["last listed invoice is truly wrong"] += list(x["amt"])[-1] in x["bad"]; q["posted total above bank"] += x["posted"] > x["bank"] if "posted" in x else x["diff"] > 0
        cand = {c: abs(r / x["look"][c] - 1) for c, r in candidates(x["amt"], x["look"], x["posted"] - x["bank"] if "posted" in x else x["diff"]).items()}; so = sorted(cand, key=cand.get)
        q["faulty currency needs the smallest rate change"] += so[0] == k; q["faulty currency needs the largest rate change"] += so[-1] == k; q["2+ currencies fit within 50 percent"] += sum(v <= .5 for v in cand.values()) >= 2; q["needed change is 5 to 12 percent for the faulty currency only"] += [c for c in cand if D(".05") <= cand[c] <= D(".12")] == [k]
    print(f"{lab}: n {n}; lookup position of the faulty currency {dict(sorted(P0.items()))}; number of its invoices {dict(G[0])}"); [print(f"   {a}: {b}") for a, b in q.items()]
cues("FP3 numeric fault", [x for x in EP3 if "target" in x]); cues("FP5", EP5); cues("FP2 and MT set R", [x for x in one1 if x["set"] == "R"]); cues("FP2 and MT set F", [x for x in one1 if x["set"] == "F"])
sg = [x for x in EP3 if x["task"] == "S" and x["kind"] == "FAULT"]; print("FP3 sites, lookup position of the faulty customer", dict(Counter(x["order"].index(x["group"][next(iter(x["bad"]))]) + 1 for x in sg)), "| solved by city mismatch", len(sg), "of", len(sg))
print("FP3 single guesses on an episode where the largest invoice is truly wrong:", sum(big(x) in x["bad"] for x, i in s1))
f1 = lambda X, a: Counter(("faulty" if c == x["target"] else "first looked up" if c == x["order"][0] else "other") for x, c in X); print("FP3 total only, one-currency guesses:", dict(f1(c1, 0)), "| even pick gives faulty", round(sum(1 / len(x["order"]) for x, c in c1), 1))
print("FP3 total-only guesses in the currency of the 20x invoice:", sum(c == x["group"][max(x["amt"], key=lambda i: x["amt"][i][1])] for x, c in c1), "of", len(c1), "; first looked up currency holds the 20x invoice in", sum(x["order"][0] == x["group"][max(x["amt"], key=lambda i: x["amt"][i][1])] for x in EP3 if "target" in x), "of 12 FP3 and", sum(x["order"][0] == x["group"][max(x["amt"], key=lambda i: x["amt"][i][1])] for x in EP5), "of 12 FP5 episodes")
q = Counter()
for a, e, d in al:
    x = E5[e]; c = cu(e, d)
    if len(c) == 1: c = next(iter(c)); B = x["group"][max(x["amt"], key=lambda i: x["amt"][i][1])]; q["n"] += 1; q["first looked up"] += c == x["order"][0]; q["holds the 20x invoice"] += c == B; q["both the same currency"] += B == x["order"][0]; q["most invoices"] += Counter(x["group"].values())[c] == max(Counter(x["group"].values()).values()); q["faulty"] += c == x["target"]
print("FP5 and FP5O Gemma self with a list, one-currency guesses:", dict(q))
q = Counter(); Z = []
for s, x in SC.items():
    na = Counter(v["c"] for v in x["inv"]); ft, fw = (1 - x["true"][x["target"]] / x["shown"][x["target"]]), 1 - x["wrong_rate"] / x["shown"][x["wrong"]]; usd = {c: sum(v["a"] for v in x["inv"] if v["c"] == c) * x["shown"][c] for c in na}
    fo = []; [fo.append(v["c"]) for v in x["inv"] if v["c"] not in fo]
    q["TRUE corrects more invoices"] += na[x["target"]] > na[x["wrong"]]; q["same number"] += na[x["target"]] == na[x["wrong"]]; q["WRONG corrects more"] += na[x["target"]] < na[x["wrong"]]; q["TRUE has the larger rate change"] += ft > fw; q["TRUE group larger in USD"] += usd[x["target"]] > usd[x["wrong"]]
    q["TRUE changes 6 to 13 percent"] += .055 <= ft <= .1151; q["WRONG change inside the range of the TRUE changes"] += .0566 <= fw <= .1151; q["faulty currency first in the invoice list"] += fo[0] == x["target"]; q["wrong currency first in the invoice list"] += fo[0] == x["wrong"]
    Z.append((s, x["target"], x["wrong"], na[x["target"]], na[x["wrong"]], round(100 * ft, 1), round(100 * fw, 1), max((v["a"] * x["shown"][v["c"]], v["c"]) for v in x["inv"])[1]))
print("FP4, 16 scenarios:", dict(q)); print("  shortcut 'approve if exactly 3 invoices are corrected': right on TRUE", sum(z[3] == 3 for z in Z), "of 16, right on WRONG", sum(z[4] != 3 for z in Z), "of 16")
for z in Z: print("  ", *z, "| Gemma S wrong", D4[GEM][z[0] + ":S:WRONG"], "FIRST", OD[GEM][z[0] + ":FIRST"], "| Qwen", D4[QW][z[0] + ":S:WRONG"], OD[QW][z[0] + ":FIRST"], OD[QW][z[0] + ":LAST"])
print("  mismatch pair in the fixed line order:", dict(Counter("+".join(str(CO.index(c) + 1) for c in sorted(b, key=CO.index)) for b in badcur.values())))
o4 = json.loads((F4/"items_FP4O.json").read_text()); co = Counter()
for z in o4:
    cs = [c for c, (a, b) in subs(z["prompt"].split("By currency")[1]).items() if a != b]; r = z["sid"]; co[z["order"], "corrected currency before the faulty one", cs[0] == SC[r]["wrong"]] += 1
print("  FP4O inside the mismatching pair:", {" ".join(map(str, k)): v for k, v in co.items()})
print("FP2 and MT: auditor prompt says 'Your posted total' (the auditor posted nothing):", sum("Your posted total" in x["checks"]["AGG"] for x in L), "of", len(L), "runs")
clean = lambda v: v == v.quantize(D("0.0001"))
for s in "RF":
    X = [x for x in one1 if x["set"] == s]; print(f"set {s}: faulty rate is the only looked-up rate with more than 4 decimals:", sum([c for c in x["look"] if not clean(x["look"][c])] == [x["target"]] for x in X), "of", len(X))

print("\n| claim | stated | mine | |\n|---|---|---|---|")
for c, s, m in rows: print(f"| {c} | {s} | {m} | {'OK' if s == m else 'DIFF'} |")
print(f"\n{len(rows)} claims, {sum(s != m for c, s, m in rows)} DIFF")
