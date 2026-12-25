"""CT: does the fresh auditor's lead need the number-form clue? Paired test on items_FP3B.json (no clue) and items_CLUE_TWINS.json (clue). PROTOCOL_CT.md.
Usage: python3 clue_test.py audit | CT_GO=1 MODEL=muse-spark-1.3 META_CAP_USD=90 python3 clue_test.py run | MODEL=... python3 clue_test.py score"""
import json, os, re, sys
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-25-reconcile-check-001"))
import fp3
FILES = {"NOCLUE": "items_FP3B.json", "CLUE": "items_CLUE_TWINS.json"}

def cells():
    X = {v: [e for e in json.loads((HERE / f).read_text()) if e["task"] == "N" and e["kind"] == "FAULT"] for v, f in FILES.items()}
    for a, b in zip(X["NOCLUE"], X["CLUE"]):
        assert (a["target"], a["pos"], a["bad"], a["listing"]) == (b["target"], b["pos"], b["bad"], b["listing"])
        pair = f"{a['target']}_{a['pos']}"
        for v, e in (("NOCLUE", a), ("CLUE", b)):
            for role in fp3.ROLES: yield f"{pair}:{v}:{role}", pair, v, role, e

def audit():
    """Recompute every number from the rendered prompts."""
    n = lambda x: D(x.replace(",", "")); q = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP); bad, seen = [], 0
    for key, _, v, role, e in cells():
        t = "\n".join(m["content"] for m in fp3.messages(e, role, "PLAIN", "AGG"))
        amt = {i: (n(a), c) for i, a, c in re.findall(r"\d+\. (INV-\d+): ([\d,]+) (\w+)", t)}
        rate = {c: r for c, r in re.findall(r"get_rate\((\w+)\) = ([\d.]+)", t)}; post = {i: n(u) for i, u in re.findall(r"posted (INV-\d+): USD ([\d,.]+\d)", t)}
        bank, tot, diff = (n(x) for x in re.search(r"settled USD ([\d,.]+\d) in total.*?posted total is USD ([\d,.]+\d) \(difference USD ([-\d,.]+\d)\)", t, re.S).groups())
        long = {c for c, r in rate.items() if len(r.split(".")[1]) > 4}
        for ok, what in ((len(amt) == 10 and set(post) == set(amt), "10 invoices posted"), (all(post[i] == q(a * D(rate[c])) for i, (a, c) in amt.items()), "posts"),
                         (tot == sum(post.values()) and diff == tot - bank and diff > 0, "totals"), (set(e["bad"]) == {i for i in amt if amt[i][1] == e["target"]}, "bad set"),
                         (long == ({e["target"]} if v == "CLUE" else set(rate)), "decimals"), ("By currency" not in t, "no subtotals")):
            seen += 1
            if not ok: bad.append((key, what))
    print(seen, "checks,", len(bad), "failed", bad[:10]); return bad

def run():
    if os.environ.get("CT_GO") != "1": raise SystemExit("paid run: needs the owner's OK, then set CT_GO=1")
    from metacall import chat
    model = os.environ["MODEL"]; p = HERE / "runs" / f"{model}.jsonl"; p.parent.mkdir(exist_ok=True)
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for key, pair, v, role, e in cells():
            if key in done: continue
            raw = chat(model, fp3.messages(e, role, "PLAIN", "AGG"), tag="CT:" + key)
            if raw is None: continue
            f.write(json.dumps({"key": key, "raw": raw[:3000], "parsed": fp3.parse_json(raw)}) + "\n"); f.flush()

def verdicts(R):
    """R: {(variant, role): {pair: {'exact': bool, 'named': bool}}}, complete."""
    n = lambda v, r, m="exact": sum(x[m] for x in R[v, r].values())
    return {"C1": n("CLUE", "aud") - n("NOCLUE", "aud") >= 5, "C2": n("NOCLUE", "aud") <= 7, "C3": n("NOCLUE", "aud") - n("NOCLUE", "self") <= 3,
            "C4": n("NOCLUE", "aud", "named") >= 10, "C5": n("CLUE", "self") - n("NOCLUE", "self") <= 3}

def score():
    got = {r["key"]: r["parsed"] for r in map(json.loads, (HERE / "runs" / f"{os.environ['MODEL']}.jsonl").read_text().splitlines())}
    R, missing, unparsed = {}, 0, 0
    for key, pair, v, role, e in cells():
        if key not in got: missing += 1; continue
        a = got[key] if isinstance(got[key], dict) else {}; unparsed += not isinstance(a.get("anything_wrong"), bool)
        w = a.get("wrong_items"); ids = set(map(str, w)) - {"unknown"} if isinstance(w, list) and a.get("anything_wrong") is True else set()
        R.setdefault((v, role), {})[pair] = {"exact": ids == set(e["bad"]), "named": bool(ids), "flag": a.get("anything_wrong") is True}
    for k, x in R.items(): print(*k, "n", len(x), {m: sum(y[m] for y in x.values()) for m in ("flag", "named", "exact")})
    if missing: print("incomplete, predictions not scored:", missing, "missing"); return
    print("unparsed", unparsed); [print(k, "MET" if v else "NOT MET") for k, v in verdicts(R).items()]
    for role in fp3.ROLES:
        a, b = R["CLUE", role], R["NOCLUE", role]; print(role, "exact, clue only", sum(a[p]["exact"] and not b[p]["exact"] for p in a), "no clue only", sum(b[p]["exact"] and not a[p]["exact"] for p in a))

if __name__ == "__main__": {"audit": audit, "run": run, "score": score}[sys.argv[1]]()
