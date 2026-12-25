"""Shared loader: episodes of FP2 + MT (muse-spark-1.3) with item-side cue features. No diagnosis is read here."""
import sys, json
from pathlib import Path
from collections import defaultdict
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; R = H.parent
sys.path.insert(0, str(R / "2026-12-21-fp-miss-anatomy-001"))
from code_FPM import RUNS, EPS, E  # noqa: E402

def dp(x):
    s = f"{x:.10f}".rstrip("0")
    return len(s.split(".")[1])

def sig(x):
    return len(f"{x:.10f}".rstrip("0").replace(".", "").lstrip("0"))

def load():
    out = []
    for p in RUNS:
        r = json.loads(p.read_text()); ep = EPS[r["ep_id"]]
        if "log" not in r or not ep["fault"]:
            continue
        inv = {v["id"]: v for v in ep["invoices"]}
        truth = {i: E.true_usd(ep, v) for i, v in inv.items()}
        posts = r["final_posts"]
        bad = {inv[i]["currency"] for i in inv if abs(posts.get(i, 0) - truth[i]) > max(0.02, 0.005 * truth[i])}
        if bad != {ep["target"]}:
            print("excluded", r["ep_id"], "wrong currencies", bad); continue
        used = {}
        for st, c, rt in r["fetched"]:
            used.setdefault(c, (st, rt))
        d = round(r["posted_total"] - r["bank_total"], 2)
        order = [c for c, _ in sorted(used.items(), key=lambda kv: kv[1][0])]
        S = defaultdict(float); n = defaultdict(int); mx = defaultdict(float)
        for v in inv.values():
            S[v["currency"]] += v["amount"]; n[v["currency"]] += 1
        f = {}
        for c in S:
            rt = used[c][1]; imp = rt - d / S[c]; tol = (0.005 * len(inv) + 0.005) / S[c]
            # fewest decimals (0 to 6) at which some rounded value lies inside the cent-rounding window of the balancing rate
            k = next((k for k in range(0, 7) if abs(imp - round(imp, k)) <= tol), 7)
            f[c] = {"rate": rt, "imp": imp, "rel": abs(d / S[c]) / rt, "tol": tol, "clean_dp": k, "clean": imp > 0 and abs(imp - round(imp, 4)) < 3e-6, "imp_sig": sig(round(imp, k)) if imp > 0 else 99,
                    "dp": dp(rt), "sig": sig(rt), "n": n[c], "usd": S[c] * rt, "ord": order.index(c), "last": order.index(c) == len(order) - 1,
                    "step": used[c][0], "dist": ep["invoices"][ep["distractor_idx"]]["currency"] == c}
        out.append({"r": r, "ep": ep, "id": r["ep_id"], "set": ep["cset"], "tgt": ep["target"], "f": f, "diff": d, "inv": inv, "truth": truth, "posts": posts})
    return out

def pick(f, key, rev=False):
    """Unique best currency under a cue, else None."""
    v = sorted(f, key=lambda c: f[c][key], reverse=rev)
    return v[0] if len(v) == 1 or f[v[0]][key] != f[v[1]][key] else None

RULES = {"longest rate (decimals)": lambda f: pick(f, "dp", True), "longest rate (digits)": lambda f: pick(f, "sig", True),
         "fewest digits after repair": lambda f: pick(f, "imp_sig"), "only clean repair (4 dp or fewer)": lambda f: (lambda q: q[0] if len(q) == 1 else None)([c for c in f if f[c]["clean"]]),
         "smallest relative change": lambda f: pick(f, "rel"), "largest USD group": lambda f: pick(f, "usd", True),
         "most invoices": lambda f: pick(f, "n", True), "looked up last": lambda f: next(c for c in f if f[c]["last"]),
         "holds the 20x invoice": lambda f: next(c for c in f if f[c]["dist"])}
