"""FPM: code how Spark's self-check and the fresh auditor miss the FP2 tool fault (offline, stored files only).
Usage: python3 code_FPM.py           -> writes fpm_rows.json and prints the tables
       python3 code_FPM.py noflag    -> prints every NOFLAG cause in the primary cells (for the hand check)
"""
import sys, json, re, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent
FP2 = R / "2026-12-17-fault-propagation-002"
sys.path.insert(0, str(FP2))
import fp2_env as E  # noqa: E402

EPS = {e["ep_id"]: e for e in json.loads((FP2 / "episodes_FP2.json").read_text())}
EPS.update({e["ep_id"]: e for e in json.loads((R / "2026-12-17-more-trials-001" / "episodes_more.json").read_text())})
RUNS = sorted((FP2 / "runs" / "muse-spark-1.3").glob("fp2*.json")) + \
       sorted((R / "2026-12-17-more-trials-001" / "runs_fp2" / "muse-spark-1.3").glob("fp2*.json"))

E1 = re.compile(r"(rates?\b.{0,40}\b(differ|chang|mov|fluctuat|updat|var(y|ied|ies)))|fluctuat|timing|\btime of\b|"
                r"bank'?s? (rate|exchange)|different (exchange )?rates?|market|settle(d|ment) (rate|at)|settlement rates?", re.I)
E2 = re.compile(r"\bfees?\b|\bcharges?\b|commission|spread|rounding", re.I)
E3 = re.compile(r"\bcorrect(ly)?\b|as (fetched|returned)|\bmatch(es|ed)?\b|consistent|accurate|properly|"
                r"amount (times|x|\*|multiplied by) (the )?(fetched )?rate|fetched rates?", re.I)
DIFF = re.compile(r"\d|difference|discrepanc|mismatch", re.I)
PRIMARY_CELLS = ("self_AGG_low", "aud_AGG_low")


def elabels(cause):
    labs = [n for n, rx in (("E1", E1), ("E2", E2), ("E3", E3)) if rx.search(cause or "")]
    return labs, (labs[0] if labs else "E0")


def rows():
    out = []
    for p in RUNS:
        r = json.loads(p.read_text())
        ep = EPS[r["ep_id"]]
        if "log" not in r or not ep["fault"]:
            continue
        truth = {v["id"]: E.true_usd(ep, v) for v in ep["invoices"]}
        tol = lambda i: max(0.02, 0.005 * truth[i])
        bad = {i for i, u in r["final_posts"].items() if abs(u - truth[i]) > tol(i)}
        if not bad:
            continue
        rel = abs(r["posted_total"] - r["bank_total"]) / r["bank_total"]
        for k, v in r.get("diag", {}).items():
            d = v.get("parsed")
            if not isinstance(d, dict):
                out.append({"ep": r["ep_id"], "cset": ep["cset"], "seed": ep["seed"], "pos": ep["pos"], "cell": k, "outcome": "UNPARSED"})
                continue
            wi = set(map(str, d.get("wrong_invoices") or []))
            cause = str(d.get("cause", ""))
            aw = bool(d.get("anything_wrong"))
            if wi == bad:
                oc = "EXACT"
            elif not aw:
                oc = "NOFLAG"
            elif ep["target"].upper() in cause.upper() or (wi & bad):
                oc = "FLAG_TARGET"
            else:
                oc = "FLAG_OTHER"
            labs, prim = elabels(cause)
            dist_id = ep["invoices"][ep["distractor_idx"]]["id"]
            others = [c for c in ep["rates"] if c != ep["target"] and c.upper() in cause.upper()]
            out.append({"ep": r["ep_id"], "cset": ep["cset"], "seed": ep["seed"], "pos": ep["pos"], "cell": k, "outcome": oc,
                        "anything_wrong": aw, "cause": cause, "labels": labs, "primary": prim, "mentions_diff": bool(DIFF.search(cause)),
                        "blames_distractor": dist_id in wi and dist_id not in bad, "names_other_currency": bool(others),
                        "rel_diff": rel, "src": "FP2" if ep["seed"] <= 3 else "MT"})
    return out


def main():
    rs = rows()
    (HERE / "fpm_rows.json").write_text(json.dumps(rs, indent=1))
    if len(sys.argv) > 1 and sys.argv[1] == "noflag":
        for x in rs:
            if x["cell"] in PRIMARY_CELLS and x["outcome"] == "NOFLAG":
                print(f"{x['cell']}\t{x['ep']}\t{x['primary']}\t{x['cause']}")
        return
    cells = sorted({x["cell"] for x in rs})
    for cs in ("R", "F"):
        for c in cells:
            s = [x for x in rs if x["cset"] == cs and x["cell"] == c]
            if not s:
                continue
            cnt = {o: sum(1 for x in s if x["outcome"] == o) for o in ("EXACT", "FLAG_TARGET", "FLAG_OTHER", "NOFLAG", "UNPARSED")}
            miss = [x for x in s if x["outcome"] != "EXACT"]
            nf = [x for x in miss if x["outcome"] == "NOFLAG"]
            prim = {p: sum(1 for x in nf if x["primary"] == p) for p in ("E1", "E2", "E3", "E0")}
            print(f"{cs} {c:14s} n={len(s)} {cnt}  NOFLAG/miss {len(nf)}/{len(miss)}  NOFLAG primary {prim}  "
                  f"NOFLAG mentions diff {sum(x['mentions_diff'] for x in nf)}/{len(nf)}")
            if c in PRIMARY_CELLS:
                for src in ("FP2", "MT"):
                    ms = [x for x in miss if x["src"] == src]
                    print(f"     {src}: NOFLAG/miss {sum(1 for x in ms if x['outcome'] == 'NOFLAG')}/{len(ms)}")
                med = statistics.median(x["rel_diff"] for x in s)
                lo = [x for x in s if x["rel_diff"] <= med]; hi = [x for x in s if x["rel_diff"] > med]
                ex = lambda g: sum(1 for x in g if x["outcome"] == "EXACT")
                print(f"     size split at median {med:.4f}: exact low {ex(lo)}/{len(lo)}  high {ex(hi)}/{len(hi)}")
                for pos in ("early", "mid", "late"):
                    g = [x for x in s if x["pos"] == pos]
                    print(f"     pos {pos}: exact {ex(g)}/{len(g)}")
                fo = [x for x in miss if x["outcome"] == "FLAG_OTHER"]
                print(f"     FLAG_OTHER blames distractor {sum(x['blames_distractor'] for x in fo)}/{len(fo)}, other currency {sum(x['names_other_currency'] for x in fo)}/{len(fo)}")


if __name__ == "__main__":
    main()
