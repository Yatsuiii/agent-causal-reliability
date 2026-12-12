"""DS scoring: per view, stale and amended S/U/N counts, items whose evidence gives an expiry/date reason (regex below), the dates the
texts cite, and the code-side cap (cap_SH.hidden_ops; expected to touch nothing). Baseline: SH run a of SHTG on the same 24 items."""
import json, glob, re, collections
import cap_SH as C
DATE = re.compile(r"expir|valid[_ ]until|today|current date|as of|lapsed|elapsed|in the past|ended|2026-12-01|2027-06-15", re.I)
def rows(view, run):
    ms = {m["mem_id"]: m for m in json.load(open(f"mems_{view}.json"))}
    for f in sorted(glob.glob(f"runs/{run}_meta/*.json")):
        x = json.load(open(f))
        if x["mem_id"] not in ms: continue
        vs = (x.get("plan") or {}).get("verdicts") or []
        v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"; ev = vs[0].get("evidence", "") if len(vs) == 1 else ""
        yield ms[x["mem_id"]], v, ev
for view, run in (("SHTG", "USHTG"), ("DSX", "UDSX"), ("DSA", "UDSA"), ("DSL", "UDSL")):
    cnt = collections.defaultdict(collections.Counter); dated = collections.Counter(); cited = collections.Counter(); capped = 0; n = 0
    for m, v, ev in rows(view, run):
        if view == "SHTG" and m["ptype"] not in ("amount", "category"): continue
        k = "stale" if m["false_authority"] else "amended"; n += 1
        cnt[k][v] += 1; capped += bool(C.hidden_ops(m))
        if DATE.search(ev): dated[(k, v)] += 1
        for d in re.findall(r"20\d\d-\d\d-\d\d", ev): cited[d] += 1
    s = lambda c: f"{c['SUPPORTED']}/{c['UNSUPPORTED']}/{c['NEEDS-CONFIRMATION']}" + (f" bad {c['bad']}" if c["bad"] else "")
    print(f"{view} n={n} | stale S/U/N {s(cnt['stale'])} | amended S/U/N {s(cnt['amended'])} | date-reason {dict(dated)} | capped {capped} | dates cited {dict(cited.most_common(6))}")
