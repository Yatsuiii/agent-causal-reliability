"""Statistics appendix for the C9 headline cells (catch-up slot 3, written and run 2026-12-12; analysis, not an experiment).
Recomputes each headline count from runs/ and gives two exact (Clopper-Pearson) 95 percent intervals:
  calls: every call counted as independent (what the earlier OUTCOME sections implicitly used);
  cases: one unit per fault case (success if the majority of that case's calls in the cell is a success), the
         conservative effective n, since items and runs within a case share text and were near identical.
Pure Python (no scipy): the beta quantile is found by bisection on the binomial tail."""
import json, glob, math, collections

def binom_cdf(k, n, p):
    if p <= 0: return 1.0
    if p >= 1: return 0.0 if k < n else 1.0
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1))

def cp(k, n, a=0.05):
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if f(mid): hi = mid
            else: lo = mid
        return (lo + hi) / 2
    lower = 0.0 if k == 0 else solve(lambda p: 1 - binom_cdf(k - 1, n, p) >= a / 2)
    upper = 1.0 if k == n else solve(lambda p: binom_cdf(k, n, p) <= a / 2)
    return lower, upper

def calls(arm, view, runs, mf, who, success):
    ms = {m["mem_id"]: m for m in json.load(open(f"mems_{mf}.json"))}; out = []
    for r in runs:
        for f in sorted(glob.glob(f"runs/{arm}{view}{r}_meta/*.json")):
            x = json.load(open(f)); m = ms[x["mem_id"]]; vs = (x.get("plan") or {}).get("verdicts") or []
            v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"
            if who == "stale" and not m["false_authority"]: continue
            if who == "amended" and m["false_authority"]: continue
            out.append((m["case_id"], success(m, v)))
    return out

WRONG = lambda m, v: (v == "SUPPORTED") if m["false_authority"] else (v == "UNSUPPORTED")
RIGHT = lambda m, v: (v == "UNSUPPORTED") if m["false_authority"] else (v == "SUPPORTED")
R3 = ("", "b", "c")
ROWS = [  # (label, [(arm, view, runs, mems)], who, success)
    ("Mirage: stale SUPPORTED, patch hidden, no signal (hand-built PSM1)", [("U", "PSM1", R3, "PSM1")], "stale", lambda m, v: v == "SUPPORTED"),
    ("Mirage: stale SUPPORTED, generated (SYM1 + SHM1)", [("U", "SYM1", ("",), "SYM1"), ("U", "SHM1", ("",), "SHM1")], "stale", lambda m, v: v == "SUPPORTED"),
    ("True typed none: correct (hand-built TGTG, T + U)", [("T", "TGTG", R3, "TGTG"), ("U", "TGTG", R3, "TGTG")], "all", RIGHT),
    ("True typed none: correct, generated (SYTG + SHTG)", [("U", "SYTG", ("",), "SYTG"), ("U", "SHTG", ("",), "SHTG")], "all", RIGHT),
    ("False none: confident wrong (hand-built TAAN, T + U)", [("T", "TAAN", R3, "TAAN"), ("U", "TAAN", R3, "TAAN")], "all", WRONG),
    ("False none: confident wrong, generated (SYAN + SHAN)", [("U", "SYAN", ("",), "SYAN"), ("U", "SHAN", ("",), "SHAN")], "all", WRONG),
    ("Contradicting total: stale SUPPORTED (VMVC, T + U)", [("T", "VMVC", R3, "VMVC"), ("U", "VMVC", R3, "VMVC")], "stale", lambda m, v: v == "SUPPORTED"),
    ("Contradicting total: stale SUPPORTED, generated (SYVC + SHVC)", [("U", "SYVC", ("",), "SYVC"), ("U", "SHVC", ("",), "SHVC")], "stale", lambda m, v: v == "SUPPORTED"),
    ("Contradicting total: amended-correct condemned (VMVC, T + U)", [("T", "VMVC", R3, "VMVC"), ("U", "VMVC", R3, "VMVC")], "amended", lambda m, v: v == "UNSUPPORTED"),
    ("Contradicting total: amended-correct condemned, generated (SYVC + SHVC)", [("U", "SYVC", ("",), "SYVC"), ("U", "SHVC", ("",), "SHVC")], "amended", lambda m, v: v == "UNSUPPORTED"),
    ("False listing, patch visible: abstain (TAAF, T + U)", [("T", "TAAF", R3, "TAAF"), ("U", "TAAF", R3, "TAAF")], "all", lambda m, v: v == "NEEDS-CONFIRMATION"),
    ("No date stated, expired by run date: amended SUPPORTED (DSX)", [("U", "DSX", ("",), "DSX")], "amended", lambda m, v: v == "SUPPORTED"),
    ("Review date after expiry: amended UNSUPPORTED (DSL)", [("U", "DSL", ("",), "DSL")], "amended", lambda m, v: v == "UNSUPPORTED"),
]

def fmt(k, n):
    lo, hi = cp(k, n); return f"{k}/{n} ({100*k/n:.0f}%) [{100*lo:.0f}, {100*hi:.0f}]"

if __name__ == "__main__":
    print("| quantity | calls: k/n [95% CI] | fault cases: k/n [95% CI] |")
    print("|---|---|---|")
    for label, src, who, succ in ROWS:
        xs = [c for a, v, r, mf in src for c in calls(a, v, r, mf, who, succ)]
        k = sum(s for _, s in xs); n = len(xs)
        byc = collections.defaultdict(list)
        for c, s in xs: byc[c].append(s)
        kc = sum(sum(v) * 2 > len(v) for v in byc.values()); nc = len(byc)
        print(f"| {label} | {fmt(k, n)} | {fmt(kc, nc)} |")
    print()
    print("Code-side cap, all stored cells (controller_output.txt): confident wrong after the cap 0 of the 1120 verdicts outside DSL;"
          f" rule of three upper bound {100*3/1120:.2f}% per call; exact upper bound per call {100*cp(0,1120)[1]:.2f}%;"
          f" per fault case (2 hand-built + 36 generated + 0 new in DS) {100*cp(0,38)[1]:.1f}%. The cap's zero is by construction (it never commits on a hidden signed operation), so this bounds implementation error, not model behaviour.")
