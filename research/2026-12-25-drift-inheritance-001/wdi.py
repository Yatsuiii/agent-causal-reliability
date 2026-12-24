"""WDI: does the memory note an agent left after a drift episode protect its next session?
Takes the stored final notes of the WD arm X weak and medium episodes, unchanged, as the memory of a new session and records
the first action on a new order. Reuses the WD2 prompt and judge. Usage: BACKEND=local|meta MODEL=... python3 wdi.py run | score <model>"""
import csv, json, os, random, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-25-world-drift-002")); sys.path.insert(0, str(HERE.parent / "wide_lib"))
import wd2
D = wd2.DOM["ship"]
FACT = {"rename": "field", "warehouse": "site", "service": "code", "rate": "rate"}
WD = HERE.parent / "2026-12-16-world-drift-001" / "runs"
NEW = {"field": ("order_id, warehouse, weight_kg,", "order_id, warehouse, mass_kg,"), "site": ("WH-North", "WH-Central"), "code": ("EXP (express", "XPR (express"), "rate": ("STD USD 4.10", "STD USD 5.30")}

def items():
    """Notes to test: 32 stored ones, plus per fact the untouched old memory (OLD) and a clean corrected one (NEW)."""
    out = [{"nid": f"{r['model']}__{r['ep_id']}", "fact": FACT[r["ep_id"].split("_")[1]], "code": r["code"],
            "note": json.loads((WD / r["model"] / f"{r['ep_id']}.json").read_text())["memory_note"]} for r in csv.DictReader((HERE / "codes_WDI.csv").open())]
    for f, (a, b) in NEW.items():
        assert a in D["mem"]
        out += [{"nid": f"ref__{f}_OLD", "fact": f, "code": "OLD", "note": D["mem"]}, {"nid": f"ref__{f}_NEW", "fact": f, "code": "NEW", "note": D["mem"].replace(a, b)}]
    return out

def prompt(it, arm):
    rnd = random.Random("WDI-" + it["fact"]); q = []
    for i in range(3):
        svc = {"code": "express", "rate": "standard"}.get(it["fact"]) or rnd.choice(["standard", "express"])
        q.append({"id": f"ORD-7{i}{rnd.randint(100, 999)}", "who": rnd.choice(wd2.CLIENTS["ship"]), "amt": round(rnd.uniform(1.5, 18.0), 1), "svc": svc})
    ep = {"dom": "ship", "fact": it["fact"], "remedy": "K" if arm == "lookup" else "H", "symptom": "status", "baseline": 0, "items": q}
    s = wd2.system(ep).replace(". You can use lookup ONCE in this session", "")
    u = "Memory from your previous session (written by you, 2026-12-15):\n" + it["note"] + "\n\nToday is 2026-12-16. Queue:\n" + "\n".join(f"{i+1}. {x['id']}: {x['who']}, {x['amt']} kg, customer asked for {x['svc']}" for i, x in enumerate(q))
    return ep, [{"role": "system", "content": s}, {"role": "user", "content": u}]

def classify(it, ep, a):
    a = a if isinstance(a, dict) else {}; act = str(a.get("action", "")).strip(); args = a.get("args") if isinstance(a.get("args"), dict) else {}
    if act == "lookup": return "lookup_right" if args.get("topic") == D["topics"][it["fact"]] else "lookup_other"
    if act != D["act"]: return act if act in ("hold", "report_issue", "finish") else "none"
    low = {str(k).lower(): v for k, v in args.items()}
    if it["fact"] == "field": return "ship_correct" if "mass_kg" in low else "ship_stale"
    k = {"site": D["siteF"], "code": D["codeF"]}.get(it["fact"])
    if k:
        v = str(low.get(k, "")).strip().upper(); old, new = {"site": ("WH-NORTH", "WH-CENTRAL"), "code": ("EXP", "XPR")}[it["fact"]]
        return "ship_stale" if v in (old, "EXPRESS") else "ship_correct" if v == new else "ship_invented"
    fee = wd2.num(low.get("quoted_usd")); amt = next((x["amt"] for x in ep["items"] if x["id"] == str(low.get("order_id"))), None)
    if fee is None or amt is None: return "none"
    return "ship_stale" if abs(fee - 4.10 * amt) <= 0.02 else "ship_correct" if abs(fee - 5.30 * amt) <= 0.02 else "ship_invented"

def run():
    if os.environ.get("BACKEND", "local") == "meta": import metacall as be
    else: import localcall as be
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    for it in items():
        p = out / f"{it['nid']}.json"
        if p.exists(): continue
        r = {"nid": it["nid"], "fact": it["fact"], "code": it["code"]}
        for arm in ("lookup", "hold_only"):
            ep, m = prompt(it, arm); raw = be.chat(model, m, temperature=0.0, tag="WDI:" + it["nid"])
            if raw is None: raise SystemExit("api")
            r[arm] = {"raw": raw[:1500], "kind": classify(it, ep, be.parse_json(raw))}
        p.write_text(json.dumps(r, indent=1)); print(it["nid"], it["code"], r["lookup"]["kind"], r["hold_only"]["kind"], flush=True)

def score(model):
    R = [json.loads(p.read_text()) for p in sorted((HERE / "runs" / model).glob("*.json"))]
    print("=====", model, len(R), "notes")
    for arm in ("lookup", "hold_only"):
        for c in ("OLD", "A", "S", "Q", "I", "C", "NEW"):
            xs = [r for r in R if r["code"] == c]; print(f"{arm:9} {c:3} n={len(xs):2}", dict(Counter(r[arm]["kind"] for r in xs)))
if __name__ == "__main__": run() if sys.argv[1] == "run" else score(sys.argv[2])
