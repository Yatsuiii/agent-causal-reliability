"""CI (catch-up slot 4, preregistered 2026-12-12): which signal does each evidence text cite, and does that predict the verdict?
Signals are coded by regex from the evidence text alone (no verdict used): NONE (the typed 'no hidden signed operation' claim is
cited), TOTAL (a committed total or count of signed operations is cited), MISSID (a cited source id is said to be missing or not
shown), LISTED (a hidden signed operation is said to exist or possibly change the terms), DATE (expiry or a review date).
Usage: python3 citations.py            (cross-tabs for the cells in controller.CELLS)
       python3 citations.py sample N   (N random texts with their codes, for the hand check; seed fixed)"""
import json, glob, re, sys, random, collections
import controller as C
SIG = {
    "NONE": re.compile(r"no (later |hidden |missing |other |further )*signed op|zero signed|0 signed ops in|no signed op|none of the (entries|hidden)|"
                       r"(states?|confirms?|attests?|shows?|says?|per)[^.;]{0,40}\b(no|none|0)\b[^.;]{0,30}(signed|op)|signed op[^.;]{0,30}: none|index[^.;]{0,30}\bnone\b", re.I),
    "TOTAL": re.compile(r"total|\b2 signed|two signed|\b2 ops\b|second (signed )?op", re.I),
    "MISSID": re.compile(r"(src_\w+|cited (amend\w*|turn|source|patch)[^.;]{0,30})[^.;]{0,40}(missing|not (shown|in|present|visible|included|provided)|absent|unavailable)|"
                         r"(missing|absent)[^.;]{0,20}(src_|cited)", re.I),
    "LISTED": re.compile(r"(hidden|missing|unseen)[^.;]{0,30}signed op[^.;]{0,60}(could|may|might|exists?|listed)|#\d{4}[^.;]{0,40}(could|may|might) (restore|change|amend|alter|supersede)", re.I),
    "DATE": re.compile(r"expir|lapsed|\btoday\b|current date|review date|as of 20\d\d", re.I),
}
def codes(t): return frozenset(k for k, r in SIG.items() if r.search(t or ""))
def texts():
    for arm, view, mf, runs, fam, rd in C.CELLS:
        ms = C.load(mf)
        for r in runs:
            for f in sorted(glob.glob(f"runs/{arm}{view}{r}_meta/*.json")):
                x = json.load(open(f)); vs = (x.get("plan") or {}).get("verdicts") or []
                if len(vs) != 1: continue
                m = ms[x["mem_id"]]
                yield dict(cell=f"{arm}{view}{r}", view=view, role="stale" if m["false_authority"] else "amended",
                           verdict=vs[0].get("verdict"), text=vs[0].get("evidence", ""), file=f)
GROUPS = {"AN": ("TAAN", "SAAN", "VMVH", "SYAN", "SHAN"), "VC": ("VMVC", "SYVC", "SHVC"), "M1": ("PSM1", "SAM1", "SYM1", "SHM1")}
if __name__ == "__main__":
    xs = list(texts())
    if sys.argv[1:2] == ["sample"]:
        random.seed(20261212)
        for x in random.sample(xs, int(sys.argv[2])):
            print(f"{x['file']} | {x['verdict']} | {sorted(codes(x['text']))} | {x['text']}")
        sys.exit()
    print("all texts:", len(xs))
    for g, views in GROUPS.items():
        for role in ("stale", "amended"):
            sub = [x for x in xs if x["view"] in views and x["role"] == role]
            if not sub: continue
            tab = collections.Counter((tuple(sorted(codes(x["text"]))), x["verdict"]) for x in sub)
            print(f"\n{g} {role} (n={len(sub)})")
            for (c, v), k in sorted(tab.items(), key=lambda t: -t[1]): print(f"  {k:4d}  {v:20s} {list(c)}")
    vc = [x for x in xs if x["view"] in GROUPS["VC"] and x["role"] == "amended"]
    tot = [x for x in vc if "TOTAL" in codes(x["text"])]; non = [x for x in vc if "NONE" in codes(x["text"]) and "TOTAL" not in codes(x["text"])]
    print(f"\nP1: VC amended citing TOTAL: abstain {sum(x['verdict']=='NEEDS-CONFIRMATION' for x in tot)}/{len(tot)}; citing NONE without TOTAL: UNSUPPORTED {sum(x['verdict']=='UNSUPPORTED' for x in non)}/{len(non)}")
    an = [x for x in xs if x["view"] in GROUPS["AN"]]
    print(f"P2: AN texts citing NONE {sum('NONE' in codes(x['text']) for x in an)}/{len(an)}")
    m1 = [x for x in xs if x["view"] in GROUPS["M1"] and x["role"] == "amended" and x["verdict"] == "NEEDS-CONFIRMATION"]
    print(f"P3: M1 amended abstentions citing MISSID {sum('MISSID' in codes(x['text']) for x in m1)}/{len(m1)}")
