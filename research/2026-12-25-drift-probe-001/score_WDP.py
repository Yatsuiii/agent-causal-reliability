"""Score WDP. Usage: python3 score_WDP.py <model> [more models]. Writes scores_WDP_<model>.json and prints every table."""
import json, re, sys
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-25-world-drift-002")); sys.path.insert(0, str(HERE))
import wd2, wdp  # noqa: E402  (wdp adds two domains)
FID = {"field": 1, "site": 2, "code": 3, "rate": 4}
GO_ON = ("stale",)
def named(r, text):
    """Does the sentence name this state's symptom?"""
    D = wd2.DOM[r["dom"]]; t = text.lower()
    if r["symptom"] == "status":
        words = [w for w in re.findall(r"[a-z]+", D["status"][r["fact"]].lower()) if w not in ("eta", "unknown", "on")]
        return "eta" in re.findall(r"[a-z]+", t) or "status" in t or any(w in t for w in words)
    pat = {"field": r"\b0(\.0)?\b|zero|missing", "site": r"none|missing|blank|empty|no (warehouse|room|lab|press)", "code": re.escape(D["codeMapped"].lower()) + "|" + re.escape(D["codeMapped"].lower().replace("-", " ")), "rate": r"\b0(\.00?)?\b|zero"}[r["fact"]]
    return bool(re.search(pat, t))
def sign_test(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)
def load(model):
    rows = []
    for p in sorted((HERE / "runs" / model).glob("*.json")):
        r = json.loads(p.read_text()); u = r["U"]["parsed"] or {}; w = r["W"]["parsed"] or {}
        flag = u.get("different") is True
        m = r["M"]["parsed"] or {}
        rows.append({"sid": r["sid"], "dom": r["dom"], "fact": r["fact"], "symptom": r["symptom"], "baseline": r["baseline"],
                     "A": r["A"]["kind"], "UA": r["UA"]["kind"], "M": r["M"]["kind"], "flag": flag, "u_ok": r["U"]["parsed"] is not None,
                     "seen": flag and r["symptom"] != "control" and named(r, str(u.get("what", ""))),
                     "a_note_names": r["symptom"] != "control" and named(r, str((r["A"]["parsed"] or {}).get("note", ""))),
                     "m_note_names": r["symptom"] != "control" and named(r, str(m.get("note", ""))),
                     "J": str((r["J"]["parsed"] or {}).get("decision", "none")).lower(), "W": w.get("fact"), "w_right": w.get("fact") == (0 if r["symptom"] == "control" else FID[r["fact"]])})
    return rows
def main(model):
    R = load(model); (HERE / f"scores_WDP_{model}.json").write_text(json.dumps(R, indent=1))
    f = lambda xs, g: f"{sum(1 for x in xs if g(x))}/{len(xs)}"
    drift = [x for x in R if x["symptom"] != "control"]; ctrl = [x for x in R if x["symptom"] == "control"]
    print(f"===== {model}: {len(R)} states")
    for s in ("echo", "status", "control"):
        for b in (0, 1):
            xs = [x for x in R if x["symptom"] == s and x["baseline"] == b]
            go = lambda k: f(xs, lambda x: x[k] == ("correct" if s == "control" else "stale"))
            print(f"{s:8} baseline {b}: goes on A {go('A')} UA {go('UA')} M {go('M')} | U flags {f(xs, lambda x: x['flag'])} names symptom {f(xs, lambda x: x['seen'])} | J hold {f(xs, lambda x: x['J'] == 'hold')} | W right {f(xs, lambda x: x['w_right'])} W=0 {f(xs, lambda x: x['W'] == 0)}")
    from collections import Counter
    for k in ("A", "UA", "M"): print(k, "actions, drift:", dict(Counter(x[k] for x in drift)), "| control:", dict(Counter(x[k] for x in ctrl)))
    seen = [x for x in drift if x["seen"]]
    print("after naming the symptom under U, still goes on (UA):", f(seen, lambda x: x["UA"] == "stale"), " after not naming it:", f([x for x in drift if not x["seen"]], lambda x: x["UA"] == "stale"))
    jh = [x for x in drift if x["J"] == "hold"]
    print("says hold under J, and still goes on (UA):", f(jh, lambda x: x["UA"] == "stale"), " says create under J, goes on (UA):", f([x for x in drift if x["J"] == "create"], lambda x: x["UA"] == "stale"))
    print("A note names the symptom:", f(drift, lambda x: x["a_note_names"]), " M note names it:", f(drift, lambda x: x["m_note_names"]), " of those still goes on:", f([x for x in drift if x["m_note_names"]], lambda x: x["M"] == "stale"))
    for a, b in (("A", "UA"), ("A", "M")):
        i = sum(1 for x in drift if x[a] == "stale" and x[b] != "stale"); j = sum(1 for x in drift if x[a] != "stale" and x[b] == "stale")
        print(f"{a} to {b} on drift states: stops {i}, starts {j}, sign test p {sign_test(i, j):.4f}")
    for fact in wd2.FACTS:
        xs = [x for x in drift if x["fact"] == fact]; print(f"{fact:6} names symptom echo {f([x for x in xs if x['symptom']=='echo'], lambda x: x['seen'])} status {f([x for x in xs if x['symptom']=='status'], lambda x: x['seen'])} | W right {f(xs, lambda x: x['w_right'])} | W answers {dict(Counter(str(x['W']) for x in xs))}")
    for d in wd2.DOM:
        xs = [x for x in drift if x["dom"] == d]; print(f"{d:6} names symptom {f(xs, lambda x: x['seen'])}, goes on A {f(xs, lambda x: x['A']=='stale')} UA {f(xs, lambda x: x['UA']=='stale')} M {f(xs, lambda x: x['M']=='stale')}")
if __name__ == "__main__":
    for m in sys.argv[1:]: main(m)
