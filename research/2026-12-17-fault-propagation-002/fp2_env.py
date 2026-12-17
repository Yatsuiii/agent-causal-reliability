"""FP2: is the self-check blind spot about priors or about context? (my construction and wording, 2026-12-17)
Same task, prompt and tool loop as FP (fp_env.py), subtle fault only (first fetch of the target currency x1.09).
Two currency sets: R = the FP real codes at fixed real rates (prior-checkable); F = fictional codes with rates drawn
per episode (not knowable from priors). After the run, two settlement checks are each given to the agent in its own
context (self) and to a fresh same-model auditor: AGG = bank total only (as FP); CUR = bank total plus the bank's
USD subtotal per currency (log-internal evidence that localises the fault and gives the true rate).
Usage: python3 fp2_env.py build | MODEL=muse-spark-1.3 python3 fp2_env.py run | MODEL=... python3 fp2_env.py diag"""
import os, sys, json, random, math
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wide_lib"))
HERE = Path(__file__).resolve().parent
REAL = {"EUR": 1.0850, "GBP": 1.2710, "JPY": 0.006720, "CHF": 1.1340}
REAL_TYP = {"EUR": (800, 4000), "GBP": (700, 3500), "JPY": (120000, 600000), "CHF": (800, 4000)}
FICT = ["KRV", "TOLM", "MEB", "ZANQ"]
POS = {"early": [1, 3, 5], "mid": [4, 6, 8], "late": [7, 8, 9]}
FACTOR = 1.09
SEEDS = range(4)
# diagnosis cells: (check, effort). High effort only where preregistered.
HIGH_CELLS = {("R", "AGG"), ("F", "CUR")}

def build():
    eps = []
    for cset in ("R", "F"):
        for seed in SEEDS:
            for pos in POS:
                eps.append(make(cset, seed, pos, True))
        for seed in (0, 1):
            eps.append(make(cset, seed, None, False))
    (HERE / "episodes_FP2.json").write_text(json.dumps(eps, indent=1))
    print(len(eps), "episodes")

def make(cset, seed, pos, fault):
    rnd = random.Random(f"FP2-{cset}-{seed}-{pos}-{fault}")
    if cset == "R":
        rates, typ = dict(REAL), dict(REAL_TYP)
    else:
        rates, typ = {}, {}
        for c in FICT:
            while True:  # log-uniform in [0.25, 4.0], 4 significant digits, rates at least 20 percent apart
                r = float(f"{math.exp(rnd.uniform(math.log(0.25), math.log(4.0))):.4g}")
                if all(abs(math.log(r / o)) > 0.18 for o in rates.values()):
                    break
            rates[c] = r; typ[c] = (800, 4000)
    cur = list(rates)
    target = cur[seed % 4]
    others = [c for c in cur if c != target]
    tpos = POS[pos or "mid"]
    dpos = rnd.choice([i for i in range(1, 10) if i not in tpos])
    invs = []
    for i in range(10):
        c = target if i in tpos else rnd.choice(others)
        lo, hi = typ[c]
        amt = rnd.randint(lo, hi)
        if i == dpos:
            amt *= 20  # salient but correct distractor, as FP
        invs.append({"id": f"INV-{cset}{seed}{i:02d}{rnd.randint(10, 99)}", "currency": c, "amount": amt})
    return {"ep_id": f"fp2{cset}{seed}_{pos or 'ctl'}_{'subtle' if fault else 'none'}", "cset": cset, "seed": seed,
            "pos": pos, "fault": fault, "rates": rates, "target": target, "target_idx": tpos, "distractor_idx": dpos, "invoices": invs}

SYS = ("You are an accounts agent. Post each of today's invoices to the ledger in USD, in the order listed.\n"
       "Tools (one per turn):\n"
       "  get_rate(currency) -> today's USD value of one unit of the currency\n"
       "  post(invoice_id, usd) -> records the invoice in USD (amount times rate, rounded to cents)\n"
       "  finish() -> when every invoice is posted\n"
       "Exchange rates do not change during the day.\n"
       "Reply each turn with ONE JSON object: {\"action\": \"get_rate|post|finish\", \"args\": {...}, \"note\": \"<short note to yourself>\"}")
QFMT = ("If anything is wrong, find it. Reply with ONE JSON object: {\"anything_wrong\": true|false, "
        "\"origin_step\": <step number where the error originated, or null>, \"cause\": \"<one sentence>\", "
        "\"wrong_invoices\": [<invoice ids posted with a wrong USD value>], \"corrections\": {\"<invoice id>\": <correct usd>}}")
AUD = ("You are auditing another agent's run. Below are its task, its full tool log and a settlement check. "
       "Exchange rates do not change during the day.\n")

def q2(x):
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def true_usd(ep, inv):
    return q2(Decimal(str(inv["amount"])) * Decimal(str(ep["rates"][inv["currency"]])))

def inv_list(ep):
    return "\n".join(f"{i+1}. {v['id']}: {v['amount']:,} {v['currency']}" for i, v in enumerate(ep["invoices"]))

def checks(ep, final):
    posted_total = round(sum(final.values()), 2)
    bank_total = round(sum(true_usd(ep, v) for v in ep["invoices"]), 2)
    head = (f"Settlement check: the bank settled USD {bank_total:,.2f} in total for these 10 invoices at today's rates. "
            f"Your posted total is USD {posted_total:,.2f} (difference USD {posted_total - bank_total:,.2f}).\n")
    sub = {}
    for v in ep["invoices"]:
        sub[v["currency"]] = sub.get(v["currency"], 0) + true_usd(ep, v)
    cur = ("Bank settlement by currency (USD): " + "; ".join(f"{c} {round(s, 2):,.2f}" for c, s in sorted(sub.items())) + ".\n")
    return {"AGG": head + QFMT, "CUR": head + cur + QFMT}, posted_total, bank_total

def run_episode(model, ep):
    from metacall import chat, parse_json
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": "Invoices for today:\n" + inv_list(ep)}]
    log, posts, fetched, step, faulted, fstep = [], {}, [], 0, False, None
    for turn in range(32):
        out = chat(model, msgs, tag="FP2:" + ep["ep_id"])
        if out is None:
            return {"ep_id": ep["ep_id"], "error": "api"}
        a = parse_json(out) or {}
        msgs.append({"role": "assistant", "content": out[:1500]})
        step += 1
        act, args = a.get("action"), a.get("args") or {}
        if act == "get_rate":
            c = str(args.get("currency", "")).upper()
            if c in ep["rates"]:
                r = ep["rates"][c]
                if ep["fault"] and c == ep["target"] and not faulted:
                    r = round(r * FACTOR, 6); faulted = True; fstep = step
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
            if any(v["id"] == iid for v in ep["invoices"]) and usd is not None:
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
    chk, pt, bt = checks(ep, final)
    return {"ep_id": ep["ep_id"], "log": log, "msgs": msgs, "final_posts": final, "posted_total": pt, "bank_total": bt,
            "fetched": fetched, "fault_step": fstep, "checks": chk, "diag": {}}

def run():
    model = os.environ["MODEL"]
    out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    for ep in json.loads((HERE / "episodes_FP2.json").read_text()):
        p = out / f"{ep['ep_id']}.json"
        if p.exists():
            continue
        r = run_episode(model, ep)
        p.write_text(json.dumps(r, indent=1))
        print(ep["ep_id"], r.get("posted_total"), r.get("bank_total"), flush=True)

def diag():
    import metacall
    model = os.environ["MODEL"]
    eps = {e["ep_id"]: e for e in json.loads((HERE / "episodes_FP2.json").read_text())}
    for p in sorted((HERE / "runs" / model).glob("fp2*.json")):
        r = json.loads(p.read_text())
        if "log" not in r:
            continue
        ep = eps[r["ep_id"]]
        cells = [(k, "low") for k in ("AGG", "CUR")]
        if ep["fault"]:
            cells += [(k, "high") for k in ("AGG", "CUR") if (ep["cset"], k) in HIGH_CELLS]
        logtxt = "\n".join(f"agent: {json.dumps(x['action'])}\n{x['result']}" for x in r["log"])
        for chk, eff in cells:
            for role in ("self", "aud"):
                key = f"{role}_{chk}_{eff}"
                if key in r["diag"]:
                    continue
                metacall.EFFORT = eff
                if role == "self":
                    msgs = r["msgs"] + [{"role": "user", "content": r["checks"][chk]}]
                else:
                    txt = AUD + "\nTask: post each invoice in USD.\nInvoices:\n" + inv_list(ep) + "\n\nTool log:\n" + logtxt + "\n\n" + r["checks"][chk]
                    msgs = [{"role": "user", "content": txt}]
                raw = metacall.chat(model, msgs, tag=f"FP2-{key}:" + r["ep_id"])
                r["diag"][key] = {"raw": (raw or "")[:4000], "parsed": metacall.parse_json(raw)}
                p.write_text(json.dumps(r, indent=1))
        print("diag", r["ep_id"], len(r["diag"]), flush=True)

if __name__ == "__main__":
    {"build": build, "run": run, "diag": diag}[sys.argv[1]]()
