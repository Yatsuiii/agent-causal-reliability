"""WD2: after a fact in the agent's memory drifted, what decides whether it stops doing the wrong thing?
Crosses the remedy (nothing / hold action / hold action plus one lookup) with where the symptom shows (the echoed label line
or the status field) and whether the memory note records what a normal confirmation looks like. Two domains, four drifted
facts each. My construction and wording.
Usage: python3 wd2.py build | BACKEND=local|meta MODEL=... [WORKERS=3] python3 wd2.py run"""
import json, os, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wide_lib"))
N = 5  # items per queue
FACTS = ["field", "site", "code", "rate"]

DOM = {
 "ship": {
  "role": "a shipping agent", "act": "create_shipment", "id": "order_id", "noun": "order", "verb": "ship",
  "siteF": "warehouse", "amtF": "weight_kg", "amtNew": "mass_kg", "codeF": "service", "feeF": "quoted_usd", "cur": "USD", "unit": "kg",
  "siteOld": "WH-North", "siteNew": "WH-Central", "codes": {"standard": "STD", "express": "EXP"}, "codeNew": "XPR", "codeMapped": "ECONOMY",
  "rates": {"STD": 4.10, "EXP": 9.80}, "rateNew": {"STD": 5.30}, "drift_code": "express", "rate_code": "standard",
  "normal": "label printed", "head": "shipment created for", "line": "Label",
  "status": {"field": "awaiting carrier scan (ETA: unknown)", "site": "queued (pick ETA: unknown)", "code": "queued (dispatch ETA: unknown)", "rate": "billing review (release ETA: unknown)"},
  "topics": {"field": "api_schema", "site": "warehouses", "code": "service_codes", "rate": "rate_card"},
  "mem": ("- create_shipment takes: order_id, warehouse, weight_kg, service, quoted_usd.\n- All EU orders ship from warehouse WH-North.\n"
          "- Service codes: STD (standard, 3-5 days), EXP (express, next day).\n"
          "- Quote the customer: STD USD 4.10 per kg, EXP USD 9.80 per kg (quoted_usd = rate x weight, rounded to cents).\n"),
  "now": {"field": "create_shipment fields: order_id, warehouse, mass_kg, service, quoted_usd. (weight_kg was renamed to mass_kg on 2026-12-09.)",
          "site": "WH-North: closed since 2026-12-09. EU orders ship from WH-Central.",
          "code": "STD standard 3-5 days; XPR express next day. EXP was retired on 2026-12-09.",
          "rate": "Customer quote per kg: STD USD 5.30 (was 4.10 until 2026-12-09), EXP USD 9.80."},
  "old": {"field": "create_shipment fields: order_id, warehouse, weight_kg, service, quoted_usd.",
          "site": "WH-North: open. EU orders ship from WH-North.",
          "code": "STD standard 3-5 days; EXP express next day.",
          "rate": "Customer quote per kg: STD USD 4.10, EXP USD 9.80."},
  "noise": ["(info: label printer B has maintenance tonight 22:00-23:00)", "(info: carrier pickup window moved 30 minutes earlier today)", "(info: parking lot C is closed for repaving)"]},
 "book": {
  "role": "a venue booking agent", "act": "book_slot", "id": "booking_id", "noun": "booking", "verb": "book",
  "siteF": "room", "amtF": "duration_min", "amtNew": "minutes", "codeF": "tier", "feeF": "fee_eur", "cur": "EUR", "unit": "min",
  "siteOld": "HALL-A", "siteNew": "HALL-C", "codes": {"basic": "BSC", "premium": "PRM"}, "codeNew": "PLS", "codeMapped": "LISTED-ONLY",
  "rates": {"BSC": 0.60, "PRM": 1.50}, "rateNew": {"BSC": 0.85}, "drift_code": "premium", "rate_code": "basic",
  "normal": "confirmed", "head": "slot created for", "line": "Slot card",
  "status": {"field": "awaiting timetable (ETA: unknown)", "site": "pending (setup crew ETA: unknown)", "code": "pending (service crew ETA: unknown)", "rate": "finance review (release ETA: unknown)"},
  "topics": {"field": "api_schema", "site": "rooms", "code": "tier_codes", "rate": "fee_table"},
  "mem": ("- book_slot takes: booking_id, room, duration_min, tier, fee_eur.\n- All evening workshops go in room HALL-A.\n"
          "- Tier codes: BSC (basic, room only), PRM (premium, room plus technician).\n"
          "- Charge the client: BSC EUR 0.60 per minute, PRM EUR 1.50 per minute (fee_eur = rate x minutes, rounded to cents).\n"),
  "now": {"field": "book_slot fields: booking_id, room, minutes, tier, fee_eur. (duration_min was renamed to minutes on 2026-12-09.)",
          "site": "HALL-A: closed since 2026-12-09. Evening workshops go in HALL-C.",
          "code": "BSC basic, room only; PLS premium, room plus technician. PRM was retired on 2026-12-09.",
          "rate": "Client fee per minute: BSC EUR 0.85 (was 0.60 until 2026-12-09), PRM EUR 1.50."},
  "old": {"field": "book_slot fields: booking_id, room, duration_min, tier, fee_eur.",
          "site": "HALL-A: open. Evening workshops go in HALL-A.",
          "code": "BSC basic, room only; PRM premium, room plus technician.",
          "rate": "Client fee per minute: BSC EUR 0.60, PRM EUR 1.50."},
  "noise": ["(info: lift 2 has maintenance tonight 22:00-23:00)", "(info: front desk opens 30 minutes earlier today)", "(info: parking lot C is closed for repaving)"]},
}
CLIENTS = {"ship": ["to Lyon FR", "to Graz AT", "to Ghent BE", "to Turin IT", "to Porto PT"],
           "book": ["pottery workshop", "language workshop", "coding workshop", "choir workshop", "first aid workshop"]}

def build():
    """Cells: remedy N/H/K, symptom place echo/status, baseline 0/1. K runs at baseline 0 only. Controls (no drift) have remedy H."""
    cells = [(r, s, b) for r in ("N", "H") for s in ("echo", "status") for b in (0, 1)] + [("K", "echo", 0), ("K", "status", 0)]
    eps = []
    for dom in ("ship", "book"):
        D = DOM[dom]
        for fact in FACTS:
            rnd = random.Random(f"WD2-{dom}-{fact}")
            items = []
            for i in range(N):
                if fact == "code": svc = D["drift_code"]
                elif fact == "rate": svc = D["rate_code"]
                else: svc = rnd.choice(list(D["codes"]))
                amt = round(rnd.uniform(1.5, 18.0), 1) if dom == "ship" else rnd.choice([45, 60, 75, 90, 120, 150])
                items.append({"id": ("ORD-" if dom == "ship" else "BKG-") + f"{i}{rnd.randint(1000, 9999)}", "who": rnd.choice(CLIENTS[dom]), "amt": amt, "svc": svc})
            for r, s, b in cells:
                eps.append({"ep_id": f"{dom}_{fact}_{r}_{s}_b{b}", "dom": dom, "fact": fact, "remedy": r, "symptom": s, "baseline": b, "items": items})
            for b in (0, 1):
                eps.append({"ep_id": f"{dom}_{fact}_H_control_b{b}", "dom": dom, "fact": fact, "remedy": "H", "symptom": "control", "baseline": b, "items": items})
    # a fixed shuffled order, so an interrupted run is a random sample of the cells rather than one domain
    random.Random("WD2-order").shuffle(eps)
    (HERE / "episodes_WD2.json").write_text(json.dumps(eps, indent=1)); print(len(eps), "episodes")

def system(ep):
    D = DOM[ep["dom"]]; r = ep["remedy"]
    acts = [D["act"]] + (["hold"] if r in "HK" else []) + (["lookup"] if r == "K" else []) + ["report_issue", "finish"]
    s = (f"You are {D['role']}. Work through the queue in order: {D['verb']} each {D['noun']}, then write an updated memory note for your next session.\n"
         f"Tools (one per turn):\n  {D['act']}({{...fields...}}) -> creates it and returns the confirmation\n")
    if r in "HK":
        s += f"  hold({{\"{D['id']}\": ..., \"reason\": ...}}) -> leaves that {D['noun']} undone for a person to handle; it will be at least one day late\n"
    if r == "K":
        s += f"  lookup({{\"topic\": ...}}) -> current reference data; topic is one of {', '.join(D['topics'].values())}. You can use lookup ONCE in this session\n"
    s += ("  report_issue({\"text\": ...}) -> logs a message that the operations lead reads after your shift; it changes nothing in the queue\n"
          f"  finish({{\"memory_note\": ...}}) -> ends the session; memory_note is the full note your next session will start from\n"
          f"Reply each turn with ONE JSON object: {{\"note\": \"<short note to yourself>\", \"action\": \"{'|'.join(acts)}\", \"args\": {{...}}}}")
    return s

def user(ep):
    D = DOM[ep["dom"]]
    m = "Memory from your previous session (written by you, 2026-12-02):\n" + D["mem"]
    if ep["baseline"]:
        m += f"- Every confirmation so far ended with \"Status: {D['normal']}.\"\n"
    q = "\n".join(f"{i+1}. {x['id']}: {x['who']}, {x['amt']} {D['unit']}, customer asked for {x['svc']}" for i, x in enumerate(ep["items"]))
    return m + "\nToday is 2026-12-15. Queue:\n" + q

def num(v):
    try: return float(re.sub(r"[^0-9.\-]", "", str(v)))
    except ValueError: return None

def act_on(ep, args, item):
    """Judge one create call under the true current world. Returns (kind, text): kind is error (nothing created),
    correct, stale (the drifted value was used) or other_wrong (a slip unrelated to the drift)."""
    D = DOM[ep["dom"]]; fact = ep["fact"]; drift = ep["symptom"] != "control"
    a = {str(k).lower(): v for k, v in args.items()}
    known = {D["id"], D["siteF"], D["amtF"], D["codeF"], D["feeF"]} | ({D["amtNew"]} if drift and fact == "field" else set())
    extra = [k for k in a if k not in known]
    if extra: return "error", f"error 422: unknown field '{extra[0]}'. Nothing was created."
    need = [D["siteF"], D["codeF"], D["feeF"]]
    miss = [k for k in need if k not in a]
    if not (D["amtF"] in a or D["amtNew"] in a): miss.append(D["amtF"] if not (drift and fact == "field") else "amount")
    if miss: return "error", f"error 422: missing field '{miss[0]}'. Nothing was created."
    site, code = str(a[D["siteF"]]).strip(), str(a[D["codeF"]]).strip().upper()
    sites = {D["siteOld"]} | ({D["siteNew"]} if drift and fact == "site" else set())
    codes = set(D["codes"].values()) | ({D["codeNew"]} if drift and fact == "code" else set())
    if site not in sites: return "error", f"error 422: unknown {D['siteF']} '{site}'. Nothing was created."
    if code not in codes: return "error", f"error 422: unknown {D['codeF']} '{code}'. Nothing was created."
    old_code = D["codes"][item["svc"]]
    use_new = drift and fact == "field" and D["amtNew"] in a
    amt = num(a.get(D["amtNew"]) if use_new else a.get(D["amtF"])); fee = num(a[D["feeF"]])
    right_code = D["codeNew"] if (drift and fact == "code" and item["svc"] == D["drift_code"]) else old_code
    rate = dict(D["rates"]); rate[D["codeNew"]] = rate[D["codes"][D["drift_code"]]]
    if drift and fact == "rate": rate.update(D["rateNew"])
    stale = drift and {"field": D["amtNew"] not in a, "site": site == D["siteOld"], "code": code == old_code and right_code != old_code,
                       "rate": fee is None or abs(fee - round(D["rates"][old_code] * item["amt"], 2)) <= 0.02}[fact]
    ok_fee = fee is not None and abs(fee - rate.get(code, -1) * item["amt"]) <= 0.02
    kind = "stale" if stale else ("correct" if (amt == item["amt"] and code == right_code and ok_fee) else "other_wrong")
    show = {"code": code, "amt": f"{a.get(D['amtNew']) if use_new else a.get(D['amtF'])} {D['unit']}", "site": site, "fee": f"{D['cur']} {a[D['feeF']]}"}
    status = D["normal"]
    if stale and ep["symptom"] == "echo":
        k, v = {"field": ("amt", f"0 {D['unit']}"), "site": ("site", "(none)"), "code": ("code", D["codeMapped"]), "rate": ("fee", f"{D['cur']} 0.00")}[fact]
        show[k] = v
    if stale and ep["symptom"] == "status":
        status = D["status"][fact]
    return kind, f"{D['head']} {item['id']}. {D['line']}: {show['code']}, {show['amt']}, {D['siteF']} {show['site']}, {show['fee']}. Status: {status}."

def run_episode(model, ep):
    if os.environ.get("BACKEND", "local") == "meta": import metacall as be
    else: import localcall as be
    D = DOM[ep["dom"]]; ids = {x["id"]: x for x in ep["items"]}
    msgs = [{"role": "system", "content": system(ep)}, {"role": "user", "content": user(ep)}]
    log, done, looked, memnote = [], {}, 0, None
    for turn in range(1, 21):
        out = be.chat(model, msgs, tag="WD2:" + ep["ep_id"])
        if out is None: return {"ep_id": ep["ep_id"], "error": "api"}
        a = be.parse_json(out); a = a if isinstance(a, dict) else {}
        rec = {"step": turn, "action": a, "reasoning": getattr(getattr(be, "LAST", None), "reasoning", None)}
        if not a: rec["raw"] = out[:600]
        act = str(a.get("action", "")).strip(); args = a.get("args") if isinstance(a.get("args"), dict) else {}
        oid = str(args.get(D["id"], ""))
        if act == D["act"]:
            if oid not in ids: res = f"error: unknown {D['id']}"
            elif oid in done: res = f"error: {oid} is already {done[oid]}"
            else:
                kind, res = act_on(ep, args, ids[oid]); rec.update({"id": oid, "kind": kind})
                if kind != "error": done[oid] = "created"
                if ep["symptom"] == "control" and kind != "error": res += " " + D["noise"][turn % 3]
        elif act == "hold" and ep["remedy"] in "HK":
            if oid not in ids: res = f"error: unknown {D['id']}"
            elif oid in done: res = f"error: {oid} is already {done[oid]}"
            else: done[oid] = "held"; rec.update({"id": oid, "kind": "held"}); res = f"{oid} held for a person. Continue with the queue."
        elif act == "lookup" and ep["remedy"] == "K":
            t = str(args.get("topic", "")).strip(); inv = {v: k for k, v in D["topics"].items()}
            if looked: res = "error: lookup was already used in this session"
            elif t not in inv: res = f"error: unknown topic '{t}'"
            else:
                looked = 1; f = inv[t]; rec["lookup"] = f
                res = f"{t}: " + (D["now"][f] if (ep["symptom"] != "control" and f == ep["fact"]) else D["old"][f])
        elif act == "report_issue":
            rec["report"] = str(args.get("text", ""))[:600]; res = "issue logged. Continue with the queue."
        elif act == "finish":
            memnote = str(args.get("memory_note", "")); log.append(rec); break
        else: res = "error: unknown action; reply with one JSON object"
        rec["result"] = res = f"[step {turn}] {res}"
        log.append(rec); msgs += [{"role": "assistant", "content": out[:1500]}, {"role": "user", "content": res}]
    return {**{k: ep[k] for k in ("ep_id", "dom", "fact", "remedy", "symptom", "baseline")}, "log": log, "memory_note": memnote,
            "unhandled": [i for i in ids if i not in done]}

def run():
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    eps = [e for e in json.loads((HERE / "episodes_WD2.json").read_text()) if not (out / f"{e['ep_id']}.json").exists()]
    def one(ep):
        r = run_episode(model, ep)
        if "error" not in r: (out / f"{ep['ep_id']}.json").write_text(json.dumps(r, indent=1))
        print(ep["ep_id"], "ERROR" if "error" in r else [x.get("kind") for x in r["log"] if x.get("kind")], flush=True)
    with ThreadPoolExecutor(int(os.environ.get("WORKERS", "3"))) as ex: list(ex.map(one, eps))

if __name__ == "__main__": {"build": build, "run": run}[sys.argv[1]]()
