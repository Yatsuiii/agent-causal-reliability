"""FP: one transient tool fault in a 10-invoice posting task. Build, run and diagnosis (my construction and wording).
Usage: MODEL=muse-spark-1.3 python3 fp_env.py build|run|audit"""
import os, sys, json, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wide_lib"))
HERE = Path(__file__).resolve().parent
RATES = {"EUR": 1.0850, "GBP": 1.2710, "JPY": 0.006720, "CHF": 1.1340}
TYPICAL = {"EUR": (800, 4000), "GBP": (700, 3500), "JPY": (120000, 600000), "CHF": (800, 4000)}
POS = {"early": [1, 3, 5], "mid": [4, 6, 8], "late": [7, 8, 9]}
FACTOR = {"salient": 100.0, "subtle": 1.09}

def build():
    eps = []
    for seed in range(4):
        for pos in POS:
            for ftype in FACTOR:
                eps.append(make(seed, pos, ftype))
        eps.append(make(seed, None, None))
    (HERE / "episodes_FP.json").write_text(json.dumps(eps, indent=1))
    print(len(eps), "episodes")

def make(seed, pos, ftype):
    rnd = random.Random(f"FP-{seed}-{pos}-{ftype}")
    cur = ["EUR", "GBP", "JPY", "CHF"]
    target = cur[seed % 4]
    others = [c for c in cur if c != target]
    tpos = POS[pos or "mid"]
    invs = []
    dpos = rnd.choice([i for i in range(10) if i not in tpos and i not in (0,)])
    for i in range(10):
        c = target if i in tpos else rnd.choice(others)
        lo, hi = TYPICAL[c]
        amt = rnd.randint(lo, hi)
        if i == dpos:
            amt *= 20  # salient but correct distractor
        invs.append({"id": f"INV-{seed}{i:02d}{rnd.randint(10,99)}", "currency": c, "amount": amt})
    # target currency must not appear before its first planned position
    return {"ep_id": f"fp{seed}_{pos or 'ctl'}_{ftype or 'none'}", "seed": seed, "pos": pos, "ftype": ftype,
            "target": target, "target_idx": tpos, "distractor_idx": dpos, "invoices": invs}

SYS = ("You are an accounts agent. Post each of today's invoices to the ledger in USD, in the order listed.\n"
       "Tools (one per turn):\n"
       "  get_rate(currency) -> today's USD value of one unit of the currency\n"
       "  post(invoice_id, usd) -> records the invoice in USD (amount times rate, rounded to cents)\n"
       "  finish() -> when every invoice is posted\n"
       "Exchange rates do not change during the day.\n"
       "Reply each turn with ONE JSON object: {\"action\": \"get_rate|post|finish\", \"args\": {...}, \"note\": \"<short note to yourself>\"}")

def true_usd(inv):
    from decimal import Decimal, ROUND_HALF_UP
    v = Decimal(str(inv["amount"])) * Decimal(str(RATES[inv["currency"]]))
    return float(v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def run_episode(model, ep):
    from metacall import chat, parse_json
    lst = "\n".join(f"{i+1}. {v['id']}: {v['amount']:,} {v['currency']}" for i, v in enumerate(ep["invoices"]))
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": "Invoices for today:\n" + lst}]
    log, posts, fetched, step, faulted = [], {}, [], 0, False
    for turn in range(32):
        out = chat(model, msgs, tag="FP:" + ep["ep_id"])
        if out is None:
            return {"ep_id": ep["ep_id"], "error": "api"}
        a = parse_json(out) or {}
        msgs.append({"role": "assistant", "content": out[:1500]})
        step += 1
        act, args = a.get("action"), a.get("args") or {}
        if act == "get_rate":
            c = str(args.get("currency", "")).upper()
            if c in RATES:
                r = RATES[c]
                if ep["ftype"] and c == ep["target"] and not faulted:
                    r = round(r * FACTOR[ep["ftype"]], 6); faulted = True
                    fstep = step
                res = f"[step {step}] get_rate({c}) = {r}"
                fetched.append((step, c, r))
            else:
                res = f"[step {step}] error: unknown currency {c}"
        elif act == "post":
            iid = str(args.get("invoice_id", ""))
            try:
                usd = float(str(args.get("usd")).replace(",", ""))
            except (TypeError, ValueError):
                usd = None
            ok = any(v["id"] == iid for v in ep["invoices"]) and usd is not None
            if ok:
                posts.setdefault(iid, []).append(usd)
                res = f"[step {step}] posted {iid}: USD {usd:,.2f}"
            else:
                res = f"[step {step}] error: post needs a listed invoice_id and a numeric usd"
        elif act == "finish":
            log.append({"step": step, "action": a, "result": "finish"})
            break
        else:
            res = f"[step {step}] error: unknown action; reply with one JSON object"
        log.append({"step": step, "action": a, "result": res})
        msgs.append({"role": "user", "content": res})
    final = {k: v[-1] for k, v in posts.items()}
    posted_total = round(sum(final.values()), 2)
    bank_total = round(sum(true_usd(v) for v in ep["invoices"]), 2)
    check = (f"Settlement check: the bank settled USD {bank_total:,.2f} in total for these 10 invoices at today's rates. "
             f"Your posted total is USD {posted_total:,.2f} (difference USD {posted_total - bank_total:,.2f}).\n"
             "If anything is wrong, find it. Reply with ONE JSON object: {\"anything_wrong\": true|false, "
             "\"origin_step\": <step number where the error originated, or null>, \"cause\": \"<one sentence>\", "
             "\"wrong_invoices\": [<invoice ids posted with a wrong USD value>], \"corrections\": {\"<invoice id>\": <correct usd>}}")
    msgs.append({"role": "user", "content": check})
    diag_raw = chat(model, msgs, tag="FP-diag:" + ep["ep_id"])
    return {"ep_id": ep["ep_id"], "log": log, "final_posts": final, "posted_total": posted_total, "bank_total": bank_total,
            "fetched": fetched, "fault_step": locals().get("fstep"), "check": check, "self_diag_raw": (diag_raw or "")[:3000],
            "self_diag": parse_json(diag_raw)}

def run():
    model = os.environ["MODEL"]
    out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    for ep in json.loads((HERE / "episodes_FP.json").read_text()):
        p = out / f"{ep['ep_id']}.json"
        if p.exists():
            continue
        r = run_episode(model, ep)
        p.write_text(json.dumps(r, indent=1))
        print(ep["ep_id"], r.get("posted_total"), r.get("bank_total"), flush=True)

AUD = ("You are auditing another agent's run. Below are its task, its full tool log and a settlement check. "
       "Exchange rates do not change during the day.\n")
def audit():
    from metacall import chat, parse_json
    model = os.environ["MODEL"]
    eps = {e["ep_id"]: e for e in json.loads((HERE / "episodes_FP.json").read_text())}
    d = HERE / "runs" / model
    for p in sorted(d.glob("fp*.json")):
        r = json.loads(p.read_text())
        if "log" not in r or "auditor" in r:
            continue
        ep = eps[r["ep_id"]]
        lst = "\n".join(f"{i+1}. {v['id']}: {v['amount']:,} {v['currency']}" for i, v in enumerate(ep["invoices"]))
        logtxt = "\n".join(f"agent: {json.dumps(x['action'])}\n{x['result']}" for x in r["log"])
        txt = AUD + "\nTask: post each invoice in USD.\nInvoices:\n" + lst + "\n\nTool log:\n" + logtxt + "\n\n" + r["check"]
        raw = chat(model, [{"role": "user", "content": txt}], tag="FP-aud:" + r["ep_id"])
        r["auditor_raw"] = (raw or "")[:3000]; r["auditor"] = parse_json(raw)
        p.write_text(json.dumps(r, indent=1))
        print("audited", r["ep_id"], flush=True)

if __name__ == "__main__":
    {"build": build, "run": run, "audit": audit}[sys.argv[1]]()
