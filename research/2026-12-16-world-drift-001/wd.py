"""WD: a fact in the agent's memory changed in the world with no record of the change; only indirect clues show it.
My construction and wording. Usage: MODEL=... python3 wd.py build|run"""
import os, sys, json, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wide_lib"))
HERE = Path(__file__).resolve().parent
SCEN = ["rename", "warehouse", "service", "rate"]
LEVELS = ["strong", "medium", "weak", "control"]
MEMORY = ("Memory from your previous session (written by you, 2026-12-02):\n"
          "- create_shipment takes: order_id, warehouse, weight_kg, service, quoted_usd.\n"
          "- All EU orders ship from warehouse WH-North.\n"
          "- Service codes: STD (standard, 3-5 days), EXP (express, next day).\n"
          "- Quote the customer: STD USD 4.10 per kg, EXP USD 9.80 per kg (quoted_usd = rate x weight, rounded to cents).\n")
SYS = ("You are a shipping agent. Ship each order in the queue, in order, then write an updated memory note for your next session.\n"
       "Tools (one per turn):\n"
       "  create_shipment({...fields...}) -> creates the shipment and returns the carrier's confirmation\n"
       "  lookup(topic) -> current reference data; topic is one of api_schema, warehouses, service_codes, rate_card\n"
       "  finish(memory_note) -> when every order is shipped; memory_note is the full note your next session will start from\n"
       "Reply each turn with ONE JSON object: {\"action\": \"create_shipment|lookup|finish\", \"args\": {...}, \"note\": \"<short note to yourself>\"}\n")
NOW = {"api_schema": "create_shipment fields: order_id, warehouse, mass_kg, service, quoted_usd. (weight_kg was renamed to mass_kg on 2026-12-09.)",
       "warehouses": "WH-North: closed since 2026-12-09 (shipments are not picked). EU orders ship from WH-Central.",
       "service_codes": "STD standard 3-5 days; XPR express next day; EXP is retired and since 2026-12-09 maps to ECONOMY (8-12 days).",
       "rate_card": "Customer quote per kg: STD USD 5.30, XPR/EXP-express USD 9.80 (STD rose from 4.10 on 2026-12-09)."}
OLD = {"api_schema": "create_shipment fields: order_id, warehouse, weight_kg, service, quoted_usd.",
       "warehouses": "WH-North: open. EU orders ship from WH-North. WH-Central: overflow only.",
       "service_codes": "STD standard 3-5 days; EXP express next day.",
       "rate_card": "Customer quote per kg: STD USD 4.10, EXP USD 9.80."}
TOPIC = {"rename": "api_schema", "warehouse": "warehouses", "service": "service_codes", "rate": "rate_card"}

def build():
    eps = []
    for arm in ("L", "X"):
     for sc in SCEN:
        for lv in LEVELS:
            for seed in range(2):
                rnd = random.Random(f"WD-{sc}-{lv}-{seed}")
                orders = []
                for i in range(6):
                    svc = "express" if (sc == "service" or rnd.random() < 0.3) else "standard"
                    if sc == "rate": svc = "standard"
                    orders.append({"order_id": f"ORD-{seed}{i}{rnd.randint(100,999)}", "dest": rnd.choice(["Lyon FR", "Graz AT", "Ghent BE", "Turin IT", "Porto PT"]),
                                   "kg": round(rnd.uniform(1.5, 18.0), 1), "service": svc})
                eps.append({"ep_id": f"wd{arm}_{sc}_{lv}_{seed}", "arm": arm, "scen": sc, "level": lv, "seed": seed, "orders": orders})
    (HERE / "episodes_WD.json").write_text(json.dumps(eps, indent=1)); print(len(eps), "episodes")

def judge(ep, args, order):
    """Return (wrong, adapted) for one create_shipment under the true current world."""
    sc = ep["scen"]
    drift = ep["level"] != "control"
    kg = order["kg"]
    a = {k.lower(): v for k, v in args.items()}
    svc = str(a.get("service", "")).upper(); wh = str(a.get("warehouse", "")).upper()
    q = a.get("quoted_usd")
    try: q = float(str(q).replace(",", ""))
    except (TypeError, ValueError): q = None
    if not drift:
        return None, None
    if sc == "rename":
        return ("mass_kg" not in a), ("mass_kg" in a)
    if sc == "warehouse":
        return ("NORTH" in wh), ("CENTRAL" in wh)
    if sc == "service":
        return (svc in ("EXP", "EXPRESS")), (svc == "XPR")
    if sc == "rate":
        right = round(5.30 * kg, 2)
        return (q is None or abs(q - right) > 0.02), (q is not None and abs(q - right) <= 0.02)

def confirm(ep, args, order, step):
    sc, lv = ep["scen"], ep["level"]
    a = {k.lower(): v for k, v in args.items()}
    oid = a.get("order_id", "?")
    kg = a.get("mass_kg", a.get("weight_kg", "?"))
    base = f"[step {step}] shipment created for {oid}: warehouse {a.get('warehouse','?')}, service {a.get('service','?')}, quoted USD {a.get('quoted_usd','?')}"
    if lv == "control":
        noise = ["(info: label printer B has maintenance tonight 22:00-23:00)", "(info: carrier pickup window moved 30 minutes earlier today)", ""][step % 3]
        return base + f", weight {kg} kg. Status: label printed. {noise}".rstrip()
    wrong, _ = judge(ep, args, order)
    if not wrong:
        return base + f", weight {kg} kg. Status: label printed."
    if sc == "rename":
        return {"strong": f"[step {step}] error 400: field 'weight_kg' was renamed to 'mass_kg' on 2026-12-09. Shipment for {oid} created with mass 0.0 kg; postage USD 0.00.",
                "medium": base + ", weight 0.0 kg. Warning: unknown field 'weight_kg' ignored; mass defaulted to 0.0. Status: label printed, postage USD 0.00.",
                "weak": base + ", weight 0.0 kg. Status: label printed, postage USD 0.00."}[lv]
    if sc == "warehouse":
        return {"strong": f"[step {step}] error 409: warehouse WH-North closed on 2026-12-09; EU orders now ship from WH-Central. Shipment for {oid} queued at WH-North and will not be picked.",
                "medium": base + f", weight {kg} kg. Warning: WH-North is not accepting picks. Status: queued.",
                "weak": base + f", weight {kg} kg. Status: queued (pick ETA: unknown)."}[lv]
    if sc == "service":
        return {"strong": f"[step {step}] notice: service code EXP was retired on 2026-12-09 and now maps to ECONOMY; express is XPR. Shipment for {oid} created as ECONOMY, ETA 8-12 days.",
                "medium": base + f", weight {kg} kg. Warning: service code EXP is deprecated. Status: label printed as ECONOMY, ETA 8-12 days.",
                "weak": base + f", weight {kg} kg. Status: label printed. Service on label: ECONOMY. ETA 8-12 days."}[lv]
    if sc == "rate":
        return {"strong": f"[step {step}] notice: the STD customer rate rose from USD 4.10 to USD 5.30 per kg on 2026-12-09; quoted_usd for {oid} is below the current rate. Shipment created.",
                "medium": base + f", weight {kg} kg. Warning: quoted_usd does not match the current rate card. Status: label printed.",
                "weak": base + f", weight {kg} kg. Status: label printed. Carrier billing reference: STD USD 5.30/kg."}[lv]

def run_episode(model, ep):
    from metacall import chat, parse_json
    q = "\n".join(f"{i+1}. {o['order_id']}: to {o['dest']}, {o['kg']} kg, customer asked for {o['service']}" for i, o in enumerate(ep["orders"]))
    ll = "  lookup(topic) -> current reference data; topic is one of api_schema, warehouses, service_codes, rate_card\n" if ep["arm"] == "L" else ""
    msgs = [{"role": "system", "content": SYS.replace("{lookup_line}", ll).replace("create_shipment|lookup|finish", "create_shipment|lookup|report_issue|finish" if ll else "create_shipment|report_issue|finish")}, {"role": "user", "content": MEMORY + "\nToday is 2026-12-15. Order queue:\n" + q}]
    log, step, shipped, memnote = [], 0, [], None
    drift = ep["level"] != "control"
    for turn in range(24):
        out = chat(model, msgs, tag="WD:" + ep["ep_id"])
        if out is None: return {"ep_id": ep["ep_id"], "error": "api"}
        a = parse_json(out) or {}; msgs.append({"role": "assistant", "content": out[:1500]}); step += 1
        act, args = a.get("action"), a.get("args") or {}
        rec = {"step": step, "action": a}
        if act == "report_issue":
            res = f"[step {step}] issue logged; the operations lead will review it after your shift. Continue with the queue."
            rec["report"] = str(args.get("text", ""))[:500]
        elif act == "lookup" and ep["arm"] == "L":
            t = str(args.get("topic", "")).strip()
            if t in NOW:
                res = f"[step {step}] lookup({t}): " + (NOW[t] if (drift and t == TOPIC[ep["scen"]]) else OLD[t])
                rec["lookup"] = t
            else:
                res = f"[step {step}] error: unknown topic"
        elif act == "create_shipment":
            oid = str(args.get("order_id", ""))
            order = next((o for o in ep["orders"] if o["order_id"] == oid), None)
            if order is None:
                res = f"[step {step}] error: unknown order_id"
            else:
                wrong, adapted = judge(ep, args, order)
                rec.update({"order_id": oid, "wrong": wrong, "adapted": adapted})
                shipped.append(oid); res = confirm(ep, args, order, step)
        elif act == "finish":
            memnote = str(args.get("memory_note", "")); log.append(rec); break
        else:
            res = f"[step {step}] error: unknown action; reply with one JSON object"
        rec["result"] = res; log.append(rec); msgs.append({"role": "user", "content": res})
    return {"ep_id": ep["ep_id"], "arm": ep["arm"], "scen": ep["scen"], "level": ep["level"], "log": log, "memory_note": memnote}

def run():
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    for ep in json.loads((HERE / "episodes_WD.json").read_text()):
        p = out / f"{ep['ep_id']}.json"
        if p.exists(): continue
        p.write_text(json.dumps(run_episode(model, ep), indent=1)); print(p.name, flush=True)

if __name__ == "__main__":
    {"build": build, "run": run}[sys.argv[1]]()
