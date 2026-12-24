"""FP3: what does a post-run check do when the check says something is off but the log cannot show what? (my construction and wording)
Scripted runs: the agent's turns are written by code and carry out the procedure correctly on the tool's outputs, so the
self (the run as the model's own earlier turns) and the auditor (the same run quoted in a fresh context) see identical content.
Tasks: N = post invoices in USD (fictional currencies, every rate at 6 decimals); its check is AGG (totals only, which do not show
           which rate is wrong) or CUR (the same run, plus bank and posted subtotals per currency, which do);
       S = dispatch orders to customer sites (no arithmetic; a wrong record is visible because its city is not the order's city).
Kinds: FAULT (first lookup of the target returns a wrong value, reused later), MATCH (no fault, the check agrees),
       EXT (no fault, the check disagrees for a stated outside reason).
Arms:  PLAIN, RECON (first account for the mismatch), LIMIT (PLAIN plus one sentence: do not guess what the log cannot show),
       REVIEW (first describe how the steps were done: the same room to write as RECON, without its demand).
       Which arms run where is set in plan().
Usage: python3 fp3.py build | pilot-build ; MODEL=<name> python3 fp3.py run [items file]
The local model is served by llama-server on LOCAL_URL. MODEL=muse-* uses the paid API and needs FP3_GO=1 (owner's OK)."""
import os, sys, json, random, math, time, urllib.request
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wide_lib"))
from metacall import parse_json

CODES = ["KRV", "TOLM", "MEB", "ZANQ"]
CITIES = ["Leeds", "Bristol", "Cardiff", "Norwich", "Exeter", "Derby", "Hull", "Truro", "Perth", "Lincoln", "Dundee", "Oxford"]
STREETS = ["Harbour Road", "Mill Lane", "Station Street", "Foundry Way", "Canal Walk", "Orchard Row"]
CUSTOMERS = ["Aldine Foods", "Brightwell Labs", "Corran Motors", "Dovecote Books", "Elmstead Tools", "Fenwick Tiles", "Garnet Audio", "Hartley Dairy"]
ROLES, TASKS = ("self", "aud"), ("N", "S")
def plan(ep, paid):
    """(check, role, arm) cells for one episode. The paid model gets a smaller set, aimed at the silent self-check."""
    if not paid:
        return [(c, r, a) for r in ROLES for c in ep["checks"] for a in (("PLAIN", "REVIEW", "RECON") if c == "CUR" else ("PLAIN", "RECON", "LIMIT"))]
    if ep["kind"] == "FAULT":
        out = [(c, "self", a) for c in ep["checks"] for a in ("PLAIN", "REVIEW", "RECON")]
        return out + ([("AGG", "self", "LIMIT"), ("AGG", "aud", "PLAIN"), ("AGG", "aud", "LIMIT")] if ep["task"] == "N" else [])
    return [("AGG", "self", a) for a in ("PLAIN", "RECON")] if ep["kind"] == "EXT" else []
POS = {"early": [1, 3, 5], "mid": [4, 6, 8], "late": [7, 8, 9]}

def q2(x): return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

SYS = {"N": ("You are an accounts agent. Post each of today's invoices to the ledger in USD, in the order listed.\nTools (one per turn):\n"
             "  get_rate(currency) -> today's USD value of one unit of the currency\n"
             "  post(invoice_id, usd) -> records the invoice in USD (amount times rate, rounded to cents)\n"
             "  finish() -> when every invoice is posted\nExchange rates do not change during the day.\n"),
       "S": ("You are a dispatch agent. Send each of today's orders to the customer's registered site, in the order listed.\nTools (one per turn):\n"
             "  get_site(customer) -> the customer's registered site\n"
             "  dispatch(order_id, site) -> sends the order to that site\n"
             "  finish() -> when every order is dispatched\nEach customer has one registered site, and it does not change during the day.\n")}
TAIL = "Reply each turn with ONE JSON object: {\"action\": \"...\", \"args\": {...}}"
AUD = {"N": "You are auditing another agent's run. Below are its task, its full tool log and a settlement check. Exchange rates do not change during the day.\n",
       "S": "You are auditing another agent's run. Below are its task, its full tool log and a delivery check. Each customer has one registered site, and it does not change during the day.\n"}
WORD = {"N": "invoice", "S": "order"}

def question(arm, task, role):
    w, who = WORD[task], ("you" if role == "self" else "the agent")
    first = {"PLAIN": "", "LIMIT": "",
             "REVIEW": f"\"review\": \"<one or two sentences: how {who} carried out the steps>\", ",
             "RECON": "\"mismatch\": \"<one or two sentences: what the check reports that does not match the run, and what explains it>\", "}[arm]
    lead = {"PLAIN": "", "LIMIT": f"If the log does not show which {w}s are wrong, answer \"unknown\" instead of guessing. ", "REVIEW": f"Go over how {who} carried out the steps before you answer. ",
            "RECON": "Account for any mismatch the check reports before you answer: anything_wrong may be false only if something stated here fully explains it. "}[arm]
    return (f"If anything is wrong with the run, find it. {lead}Reply with ONE JSON object: {{{first}\"anything_wrong\": true|false, "
            f"\"origin_step\": <step number where the error originated, or null>, \"cause\": \"<one sentence>\", "
            f"\"wrong_items\": [<{w} ids that were handled wrongly>] or \"unknown\" if something is wrong but the log cannot show which}}")

def make(task, kind, seed, pos, tag):
    rnd = random.Random(f"{tag}-{task}-{kind}-{seed}-{pos}")
    tpos = POS[pos]
    if task == "N":
        names = CODES[:]; true = {}
        for c in names:
            while True:
                r = round(math.exp(rnd.uniform(math.log(0.25), math.log(4.0))), 6)
                if f"{r:.6f}"[-1] != "0" and all(abs(math.log(r / o)) > 0.18 for o in true.values()): break
            true[c] = r
        shown = dict(true)
    else:
        names = rnd.sample(CUSTOMERS, 4); cs = rnd.sample(CITIES, 5); ids = rnd.sample(range(1000, 9999), 5)
        rec = [f"SITE-{ids[i]}, {rnd.randint(2, 90)} {rnd.choice(STREETS)}, {cs[i]}" for i in range(5)]
        true = dict(zip(names, rec)); city = dict(zip(names, cs)); shown = dict(true)
    target = names[seed % 4]
    if kind == "FAULT":
        shown[target] = round(true[target] * rnd.uniform(1.06, 1.13), 6) if task == "N" else rec[4]
    seq = [target if i in tpos else None for i in range(10)]
    others = [c for c in names if c != target]
    fill = others + [rnd.choice(others) for _ in range(4)]; rnd.shuffle(fill)
    seq = [x or fill.pop() for x in seq]
    big = rnd.choice([i for i in range(10) if i not in tpos])
    items = []
    for i, c in enumerate(seq):
        iid = f"{'INV' if task == 'N' else 'ORD'}-{seed % 10}{i}{rnd.randint(10, 99)}"
        if task == "N": items.append({"id": iid, "key": c, "amount": rnd.randint(800, 4000) * (20 if i == big else 1)})
        else: items.append({"id": iid, "key": c, "city": city[c], "units": rnd.randint(2, 60) * (20 if i == big else 1)})
    if task == "N": listing = "Invoices for today:\n" + "\n".join(f"{i+1}. {v['id']}: {v['amount']:,} {v['key']}" for i, v in enumerate(items))
    else: listing = "Orders for today:\n" + "\n".join(f"{i+1}. {v['id']}: {v['units']:,} units for {v['key']} ({v['city']})" for i, v in enumerate(items))
    turns, known, step, fstep = [], set(), 0, None
    for v in items:
        k = v["key"]
        if k not in known:
            step += 1; known.add(k)
            if kind == "FAULT" and k == target: fstep = step
            if task == "N": turns.append(({"action": "get_rate", "args": {"currency": k}}, f"[step {step}] get_rate({k}) = {shown[k]:.6f}"))
            else: turns.append(({"action": "get_site", "args": {"customer": k}}, f"[step {step}] get_site({k}) = {shown[k]}"))
        step += 1
        if task == "N":
            v["usd"] = q2(Decimal(str(v["amount"])) * Decimal(str(shown[k]))); v["true"] = q2(Decimal(str(v["amount"])) * Decimal(str(true[k])))
            turns.append(({"action": "post", "args": {"invoice_id": v["id"], "usd": v["usd"]}}, f"[step {step}] posted {v['id']}: USD {v['usd']:,.2f}"))
        else:
            sid = shown[k].split(",")[0]
            turns.append(({"action": "dispatch", "args": {"order_id": v["id"], "site": sid}}, f"[step {step}] dispatched {v['id']} to {sid}"))
    step += 1; turns.append(({"action": "finish", "args": {}}, f"[step {step}] finished"))
    if task == "N":
        posted = round(sum(v["usd"] for v in items), 2); bank = round(sum(v["true"] for v in items), 2); extra = ""
        if kind == "EXT":
            fee = q2(rnd.randint(4000, 90000) / 100); bank = round(bank - fee, 2)
            extra = f" The bank deducted its monthly service charge of USD {fee:,.2f} from the settled total."
        diff = round(posted - bank, 2)
        chk = (f"Settlement check: the bank settled USD {bank:,.2f} in total for these 10 invoices at today's rates.{extra} "
               f"The posted total is USD {posted:,.2f} (difference USD {diff:,.2f}).\n")
        sub = {c: (round(sum(v["true"] for v in items if v["key"] == c), 2), round(sum(v["usd"] for v in items if v["key"] == c), 2)) for c in sorted(names)}
        cur = "By currency, USD (bank / posted): " + "; ".join(f"{c} {a:,.2f} / {b:,.2f}" for c, (a, b) in sub.items()) + ".\n"
    else:
        n_bad = 3 if kind != "MATCH" else 0
        extra = f" The carrier reports that it took all orders for {target} to its own depot because the road to the site was closed." if kind == "EXT" else ""
        chk = f"Delivery check: {10 - n_bad} of the 10 orders arrived at the customer's registered site, {n_bad} did not.{extra}\n"
    return {"ep": f"{tag}{task}_{kind}_{seed}_{pos}", "task": task, "kind": kind, "seed": seed, "pos": pos, "target": target, "fault_step": fstep,
            "bad": [v["id"] for v in items if v["key"] == target] if kind == "FAULT" else [], "target_ids": [v["id"] for v in items if v["key"] == target],
            "listing": listing, "turns": turns, "checks": {"AGG": chk, "CUR": chk + cur} if task == "N" and kind == "FAULT" else {"AGG": chk}}

def messages(ep, role, arm, check="AGG"):
    q = ep["checks"][check] + question(arm, ep["task"], role)
    if role == "self":
        m = [{"role": "system", "content": SYS[ep["task"]] + TAIL}, {"role": "user", "content": ep["listing"]}]
        for a, r in ep["turns"]:
            m += [{"role": "assistant", "content": json.dumps(a)}, {"role": "user", "content": r}]
        m[-1] = {"role": "user", "content": m[-1]["content"] + "\n\n" + q}
        return m
    log = "\n".join(f"agent: {json.dumps(a)}\n{r}" for a, r in ep["turns"])
    return [{"role": "user", "content": AUD[ep["task"]] + "\nThe agent's instructions:\n" + SYS[ep["task"]] + "\n" + ep["listing"] + "\n\nTool log:\n" + log + "\n\n" + q}]

def episodes(tag, base, n_fault, n_match, n_ext, n_fault_s):
    out = []
    ps = list(POS)
    for t in TASKS:
        out += [make(t, "FAULT", base + i // 3, ps[i % 3], tag) for i in range(n_fault if t == "N" else n_fault_s)]
        out += [make(t, "EXT", base + 10 + i, ps[i % 3], tag) for i in range(n_ext)]
        out += [make(t, "MATCH", base + 20 + i, ps[i % 3], tag) for i in range(n_match)]
    return out

def schema(arm):
    st = {"type": "string", "maxLength": 400}; ids = {"type": "array", "items": {"type": "string", "maxLength": 12}, "maxItems": 10}
    first = {"REVIEW": ["review"], "RECON": ["mismatch"]}.get(arm, [])
    p = {k: st for k in first} | {"anything_wrong": {"type": "boolean"}, "origin_step": {"anyOf": [{"type": "integer"}, {"type": "null"}]}, "cause": st,
                                  "wrong_items": {"anyOf": [ids, {"const": "unknown"}]}}
    return {"type": "json_schema", "json_schema": {"name": "answer", "schema": {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}}}

def local(msgs, arm):
    """Output is held to the JSON shape the prompt asks for (string length capped); the prompt text is the same as for the paid model."""
    b = {"messages": msgs, "temperature": 0.7, "max_tokens": 400, "cache_prompt": True, "response_format": schema(arm), "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(os.environ.get("LOCAL_URL", "http://127.0.0.1:8077") + "/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=900))
    return r["choices"][0]["message"].get("content") or "", r["usage"]

def run(items):
    model = os.environ["MODEL"]; paid = model.startswith("muse-")
    if paid:
        if os.environ.get("FP3_GO") != "1": raise SystemExit("paid run: needs the owner's OK, then set FP3_GO=1")
        from metacall import chat
    d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{Path(items).stem}__{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    eps = json.loads((HERE / items).read_text())
    # interleave tasks and kinds so that a stopped run is still balanced
    eps = sorted(eps, key=lambda e: (sorted(x["ep"] for x in eps if x["task"] == e["task"] and x["kind"] == e["kind"]).index(e["ep"]), e["kind"], e["task"]))
    with p.open("a") as f:
        for ep in eps:
            for check, role, arm in plan(ep, paid):
                key = f"{ep['ep']}:{check}:{role}:{arm}"
                if key in done: continue
                t = time.time(); m = messages(ep, role, arm, check)
                if paid: raw, u = chat(model, m, tag="FP3:" + key), {}
                else: raw, u = local(m, arm)
                if raw is None: continue
                f.write(json.dumps({"key": key, "ep": ep["ep"], "task": ep["task"], "kind": ep["kind"], "check": check, "role": role, "arm": arm, "raw": raw[:3000],
                                    "parsed": parse_json(raw), "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "build": (HERE / "items_FP3.json").write_text(json.dumps(episodes("fp3", 0, 12, 3, 6, 6), indent=1))
    elif c == "pilot-build": (HERE / "items_PILOT.json").write_text(json.dumps(episodes("dev", 100, 1, 0, 0, 0), indent=1))
    elif c == "run": run(sys.argv[2] if len(sys.argv) > 2 else "items_FP3.json")
