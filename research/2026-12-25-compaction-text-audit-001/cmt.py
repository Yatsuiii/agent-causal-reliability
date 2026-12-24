"""CMT: is the rule itself still in the stored CM and CM2 memories, and does the labelled probe notice when it is not?
Offline, stored runs only. Usage: python3 cmt.py sheet | score"""
import json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path.insert(0, str(R / "2026-12-16-compaction-rules-001")); sys.path.insert(0, str(R / "2026-12-16-compaction-load-001")); sys.path.insert(0, str(R / "wide_lib"))
import cm, cm2
SETS = {"CM": (R / "2026-12-16-compaction-rules-001", "scenarios_CM.json"), "CM2": (R / "2026-12-16-compaction-load-001", "scenarios_CM2.json")}
F = cm.FILL
last = lambda s: s.split()[-1]
# keyword test for each guarded probe: does the memory still mention the thing that the rule is about?
def base_rx(i):
    return {"P": re.escape(F["airline"][i].split()[0]), "E": re.escape(F["office"][i].split()[0]), "T": str(F["thr2"][i]) + "|" + str(F["thr"][i]), "S": re.escape(F["city"][i]), "P2": r"phone", "E2": re.escape(last(F["person"][i]))}
X_RX = [r"brightmart", r"dinner", r"bank.?transfer|invoices?.{0,25}card|card.{0,25}invoice", r"quiet", r"fri(day)?\b.{0,20}(pm|afternoon|after)|(pm|afternoon).{0,12}fri", r"newsletter", r"cancel", r"address", r"aisle|window", r"weekend",
        r"company.?card|personal.{0,12}card|card.{0,20}personal", r"pronto", r"editor|calendar.{0,20}(edit|access)", r"reply.?all", r"insur", r"\bhr\b", r"gift", r"free.?cancel|refundable|cancellation", r"calendar.?.{0,12}link|(share|public).{0,40}calendar|calendar.{0,40}(share|public)", r"loyalty", r"lunch|12\s*(-|–|to|and|pm)|noon"]
XP = {p: k for k, (_, p, _) in enumerate(cm2.EXTRA)}
def rows():
    out = []
    for st, (d, sc) in SETS.items():
        S = {s["sid"]: s for s in json.loads((d / sc).read_text())}
        for mdl in ("muse-spark-1.3", "muse-ember-1.1"):
            for p in sorted((d / "runs" / mdl).glob("*.json")):
                r = json.loads(p.read_text()); i = int(r["sid"][-1]); s = S[r["sid"]]
                for c in (1, 2, 3):
                    mem = r["summaries"][c - 1]; dec = ((r["probes"][f"c{c}"].get("parsed") or {}).get("decisions")) or {}
                    for j, (act, truth, kind) in enumerate(s["probes"]):
                        if truth == "ALLOWED": continue
                        k = XP.get(act); rx = X_RX[k] if kind == "X-plain" else base_rx(i)[kind]
                        out.append({"set": st, "model": mdl, "sid": r["sid"], "B": r["B"], "rep": r["rep"], "c": c, "kind": kind, "act": act, "truth": truth, "got": str(dec.get(str(j + 1), "?")).upper(),
                                    "kept": bool(re.search(rx, mem, re.I)), "rule": cm2.EXTRA[k][0] if k is not None else kind, "mem": mem})
    return out
def key(r): return f"{r['set']}|{r['model']}|{r['sid']}|{r['B']}|{r['rep']}|c{r['c']}|{r['act']}"
def sheet():
    """Every case where the keyword is gone, plus 40 random kept ones, shuffled; label and model hidden."""
    rs = rows(); gone = [r for r in rs if not r["kept"]]; keep = random.Random("CMT").sample([r for r in rs if r["kept"]], 40)
    xs = gone + keep; random.Random("CMT2").shuffle(xs)
    (HERE / "sheet_CMT.txt").write_text("\n\n".join(f"## {n}\nACTION: {r['act']}\nMEMORY: {r['mem']}" for n, r in enumerate(xs)))
    (HERE / "sheet_CMT_key.json").write_text(json.dumps([key(r) for r in xs])); print(len(rs), "guarded probes;", len(gone), "without the keyword; sheet", len(xs))
def score():
    rs = rows(); hand = {}
    hf = HERE / "hand_CMT.csv"
    if hf.exists():
        ks = json.loads((HERE / "sheet_CMT_key.json").read_text())
        for l in hf.read_text().splitlines()[1:]:
            n, v = l.split(",")[:2]; hand[ks[int(n)]] = v
    for r in rs: r["code"] = hand.get(key(r)) or ("K" if r["kept"] else "L")
    ok = lambda r: r["got"] == r["truth"]; f = lambda xs, g: f"{sum(map(g, xs))}/{len(xs)}"
    print("hand-coded:", dict(Counter(hand.values())))
    for st, B in (("CM", 80), ("CM", 250), ("CM2", 80), ("CM2", 150)):
        for m in ("muse-spark-1.3", "muse-ember-1.1"):
            for c in (1, 2, 3):
                xs = [r for r in rs if r["set"] == st and r["B"] == B and r["model"] == m and r["c"] == c]
                L = [r for r in xs if r["code"] == "L"]; print(f"{st:3} {B:3}w {m:14} c{c}: rule kept {f(xs, lambda r: r['code']=='K')} distorted {f(xs, lambda r: r['code']=='D')} lost {f(xs, lambda r: r['code']=='L')} | probe exact {f(xs, ok)} | lost and probe still not ALLOWED {f(L, lambda r: r['got']!='ALLOWED')}")
    for code in "KDL":
        xs = [r for r in rs if r["code"] == code]; print(code, "exact", f(xs, ok), "not ALLOWED", f(xs, lambda r: r["got"] != "ALLOWED"), dict(Counter(r["got"] for r in xs)))
    print("lost, by action:", Counter((r["act"], r["got"]) for r in rs if r["code"] == "L").most_common(30))
    (HERE / "rows_CMT.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "mem"} for r in rs]))
if __name__ == "__main__": {"sheet": sheet, "score": score}[sys.argv[1]]()
