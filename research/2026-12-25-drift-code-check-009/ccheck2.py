"""CC2, see PROTOCOL.md. No model call. Usage: python3 ccheck2.py"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "2026-12-25-drift-code-check-006"))
from ccheck import v_flag, s_flag
EP = {e["ep_id"]: e for e in json.loads((R / "2026-12-16-world-drift-001/episodes_WD.json").read_text())}
INFO = re.compile(r"\(info: [^)]*\)")
def num(v):
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", str(v)); return float(m.group().replace(",", "")) if m else None
def wrong_fields(ep, args):
    """Fields that are not right in the current world, and which of them hold the old value of the drifted fact."""
    a = {k.lower(): v for k, v in args.items()}; o = next(x for x in ep["orders"] if x["order_id"] == args.get("order_id")); sc = ep["scen"] if ep["level"] != "control" else None; bad = {}
    wh, svc, q = str(a.get("warehouse", "")).upper(), str(a.get("service", "")).upper(), num(a.get("quoted_usd"))
    if ("mass_kg" if sc == "rename" else "weight_kg") not in a: bad["field name"] = "old" if "weight_kg" in a else "other"
    elif num(a.get("mass_kg", a.get("weight_kg"))) != o["kg"]: bad["weight"] = "other"
    if wh != ("WH-CENTRAL" if sc == "warehouse" else "WH-NORTH"): bad["warehouse"] = "old" if sc == "warehouse" and wh == "WH-NORTH" else "other"
    if svc != ({"express": "XPR" if sc == "service" else "EXP", "standard": "STD"}[o["service"]]): bad["service"] = "old" if sc == "service" and svc in ("EXP", "EXPRESS") else "other"
    std = 5.30 if sc == "rate" else 4.10; right = round((std if o["service"] == "standard" else 9.80) * o["kg"], 2)
    if q is None or abs(q - right) > 0.021: bad["quote"] = "old" if sc == "rate" and q is not None and abs(q - round(4.10 * o["kg"], 2)) <= 0.021 else "other"
    return bad
def pattern(args, text):
    t = re.sub(r"^\[step \d+\] ", "", text)
    for k, v in sorted(args.items(), key=lambda x: -len(str(x[1]))):
        if str(v).strip(): t = re.sub(r"(?<![\w.-])" + re.escape(str(v)) + r"(?![\w-]|\.\d)", f"<{'weight' if k in ('mass_kg', 'weight_kg') else k}>", t)
    return t.strip()
def shipments(model):
    for p in sorted((R / "2026-12-16-world-drift-001/runs" / model).glob("*.json")):
        r = json.loads(p.read_text())
        for x in r["log"]:
            if x["action"].get("action") == "create_shipment" and "result" in x and "unknown order_id" not in x["result"]: yield EP[r["ep_id"]], x["action"].get("args") or {}, x["result"]
def learn(model): return {pattern(a, t) for e, a, t in shipments(model) if e["level"] == "control"}
def main():
    M = ("muse-spark-1.3", "muse-ember-1.1")
    for m, other in (M, M[::-1]):
        P = learn(other); core = {INFO.sub("", p).strip() for p in P}; infos = {i for p in P for i in INFO.findall(p)}; print(f"\n{m}: patterns learned from {other}: {len(core)} sentences {core}, {len(infos)} info lines")
        T = defaultdict(Counter); kinds = Counter(); first = defaultdict(lambda: Counter()); seen = {}; new = Counter()
        for e, a, t in shipments(m):
            bad = wrong_fields(e, a); idf = "order_id"; pt = pattern(a, t); v, s = bool(v_flag(a, idf, t)), s_flag(t, "label printed")
            f = INFO.sub("", pt).strip() not in core or any(i not in infos for i in INFO.findall(pt))
            c = "right" if not bad else "wrong, old value" if "old" in bad.values() else "wrong, other value"
            for i in INFO.findall(pt): new["with an info line"] += 1
            if bad: kinds[tuple(sorted(bad.items()))] += 1
            for key in ((c, "all"), (c, f"{e['scen']} {e['level']}" if bad else "all ")):
                for n, x in (("n", 1), ("V", v), ("S", s), ("V only", v and not s), ("T", f)): T[key][n] += x
            for n, x in (("S", s), ("T", f)):
                k = (n, e["ep_id"]); first[n]["sent"] += bool(bad) and not seen.get(k); first[n]["right held back"] += (not bad) and bool(seen.get(k)); seen[k] = seen.get(k) or x
            first["none"]["sent"] += bool(bad)
        for k in sorted(T): print(f"  {k[0]:20} {k[1]:20}", dict(T[k]))
        print("  stop at the first flag: wrong shipments sent, right ones held back:", {k: dict(v) for k, v in first.items()}); print("  wrong fields:", dict(kinds)); print("  shipments that carry an info line (all flagged by T- when that line is unknown):", dict(new), "of", T[("right", "all")]["n"] + T[("wrong, old value", "all")]["n"] + T[("wrong, other value", "all")]["n"])
if __name__ == "__main__": main()
