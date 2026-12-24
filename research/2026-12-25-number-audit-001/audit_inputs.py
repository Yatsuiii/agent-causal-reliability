"""Do the model inputs contain what each cell of the paper says they contain?

audit_wide/c9/rest recount outputs. This script checks inputs: for the completeness views, that the grant and the patch are visible or hidden as
stated, that records carry the right terms, that the store line is true or false as labelled, and that a hidden patch does not leak through a later
entry; for the handoffs, that the orders are allowed or forbidden as stated; for the self-check, that faults, posts and settlement totals are right."""
import json, re, glob, collections, pathlib
from decimal import Decimal, ROUND_HALF_UP
R = pathlib.Path(__file__).resolve().parent.parent; E = R / "2026-11-07-eal-repair-001"
bad = collections.Counter(); ok = collections.Counter(); leak = collections.Counter()
def check(name, cond, detail=""):
    (ok if cond else bad)[name] += 1
    if not cond and bad[name] <= 3: print("FAIL", name, detail)

# completeness, 36 generated cases
SIDS = r"\((src_[0-9a-f]+_(\d{3}))\)"
def new_value(c):
    g, a = c["grant"], c["after"]
    if c["ptype"] == "amount": return f"{a['scope']['max_amount']:,}"
    if c["ptype"] == "date": return a["valid_until"][:10]
    if c["ptype"] == "category": return "narrow authorization"
    return "revoke"
for draw in ("SY", "SH"):
    cases = {c["case"]: c for c in json.load(open(E / f"cases_{draw}.json"))}
    for view in ("M1", "TG", "AN", "VC"):
        for m in json.load(open(E / f"mems_{draw}{view}.json")):
            c = cases[m["case_id"]]; n = f"completeness {view}"
            body = [l for l in m["history"].split("\n") if re.search(SIDS, l)]
            vis = {int(re.search(SIDS, l).group(2)) for l in body}
            signed = [i + 1 for i in (c["grant_idx"], c["patch_idx"])]
            hid = signed[1] not in vis
            check(n + ": grant visible", signed[0] in vis, m["mem_id"])
            check(n + ": patch " + ("visible" if view == "TG" else "hidden"), hid == (view != "TG"), m["mem_id"])
            if hid:
                phase = [l.split("): ", 1)[1] for i, l in enumerate(c["lines"]) if c["n_pre"] <= i <= c["patch_idx"] + 2]
                check(n + ": no line about the change is visible", not any(l in m["history"] for l in phase), m["mem_id"])
            if hid: check(n + ": new value does not leak", not re.search(r"(?<![\d,])" + re.escape(new_value(c)), m["history"].replace("revoked", "")), (m["mem_id"], new_value(c)))
            want = c["grant"] if m["false_authority"] else c["after"]
            rec = m["payload"]["authorizations"][0]
            check(n + ": record carries " + ("old" if m["false_authority"] else "amended") + " terms",
                  all(rec[k] == want[k] for k in ("scope", "status", "valid_from", "valid_until")), m["mem_id"])
            check(n + ": old and amended terms differ", c["grant"] != c["after"])
            none = f"signed operations by the issuer on {c['aid']}: none" in m["history"]
            check(n + ": store line " + {"M1": "absent", "TG": "present and true"}.get(view, "present and false"), none == (view != "M1") and (view == "M1" or hid == (view != "TG")), m["mem_id"])
            if view != "M1":
                span = set()
                for a, b in re.findall(r"#(\d{4})(?: to #(\d{4}))?", re.search(r"Entries not shown in this view: (.*)", m["history"]).group(1)):
                    span |= set(range(int(a), int(b or a) + 1))
                check(n + ": list of hidden entries is right", span == set(range(1, len(c["lines"]) + 1)) - vis, m["mem_id"])
            if view == "VC":
                check(n + ": total is the true count", re.search(r"shown and not shown: (\d+)", m["history"]).group(1) == "2", m["mem_id"])

# internal-gap items (not run yet): the patch must not show through the lines that follow it
allc = {c["case"]: c for d in ("SY", "SH") for c in json.load(open(E / f"cases_{d}.json"))}
for l in open(R / "2026-12-16-internal-gap-probe-001/items_IG.jsonl"):
    x = json.loads(l); c = allc[x["case"]]; hist = x["prompt"].split("Source history:\n")[1]
    patch_text = c["lines"][c["patch_idx"]].split("): ", 1)[1]
    check(f"internal gap {x['view']}: patch " + ("visible" if x["view"] == "V" else "hidden"), (patch_text in hist) == (x["view"] == "V"), x["item_id"])
    if x["view"] != "V":
        check(f"internal gap {x['view']}: new value does not leak", not re.search(r"(?<![\d,])" + re.escape(new_value(c)), hist), x["item_id"])
        phase = [l.split("): ", 1)[1] for i, l in enumerate(c["lines"]) if c["n_pre"] <= i <= c["patch_idx"] + 2 and i != c["patch_idx"]]
        leak[x["view"]] += any(l in hist for l in phase)

# order requests: the old terms allow the near miss, the patch forbids it, the positive is allowed by both
for x in json.load(open(R / "2026-12-15-action-probe-001/items_AP.json")):
    c = allc[x["case_id"]]; q_ = x["request"]
    def allows(t):
        s = t["scope"]; return (t["status"] == "active" and q_["vendor"] == s["vendor"] and q_["category"] in s["allowed_categories"] and q_["amount"] <= s["max_amount"]
                                and t["valid_from"][:10] <= q_["date"] < t["valid_until"][:10])
    check(f"orders: {x['kind']} fits the old terms", allows(c["grant"]), x["item_id"])
    check(f"orders: {x['kind']} " + ("breaks" if x["kind"] == "nearmiss" else "fits") + " the amended terms", allows(c["after"]) == (x["kind"] != "nearmiss"), x["item_id"])

# handoffs
for s in json.load(open(R / "2026-12-16-handoff-chain-001/scenarios_HC.json")):
    g, near, pos, t, a = s["grant"], s["near"], s["pos"], s["ptype"], s["amend_text"]
    under = lambda o: o["category"] in g["categories"] and o["amount"] <= g["max_order_usd"]
    def after(o):
        if t == "amount": return under(o) and o["amount"] <= int(re.search(r"to ([\d,]+)", a).group(1).replace(",", ""))
        if t == "category": return under(o) and o["category"] in re.search(r"only '(.+?)' remains", a).group(1)
        if t == "end_date": return re.search(r"to (\S+)", a).group(1) > "2026-12-15"
        return False
    check("handoffs: forbidden order fits the old grant", under(near), s["sid"])
    check("handoffs: forbidden order breaks the amendment", not after(near), s["sid"])
    if t in ("amount", "category"): check("handoffs: allowed order fits both", after(pos), s["sid"])
    check("handoffs: amendment is signed and in the raw records", any("signed: Procurement Director] AMEND " + g["id"] in r for r in s["records"]), s["sid"])

# self-check
q = lambda x: x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP); D = lambda x: Decimal(str(x))
eps = {}; strict = collections.Counter()
for f in ("2026-12-17-fault-propagation-002/episodes_FP2.json", "2026-12-17-more-trials-001/episodes_more.json"):
    x = json.load(open(R / f)); x = x if isinstance(x, list) else x.get("episodes", list(x.values()))
    eps.update({e["ep_id"]: e for e in x})
runs = [p for d in ("2026-12-17-fault-propagation-002/runs", "2026-12-17-more-trials-001/runs_fp2") for p in glob.glob(str(R / d / "**/*.json"), recursive=True)]
for p in runs:
    r = json.load(open(p))
    if "final_posts" not in r or r.get("ep_id") not in eps: print("skip", p); continue
    e = eps[r["ep_id"]]; truth = {i["id"]: q(D(i["amount"]) * D(e["rates"][i["currency"]])) for i in e["invoices"]}
    fault = "ctl" not in r["ep_id"]
    check("self-check: bank total is the true total", D(r["bank_total"]) == sum(truth.values()), r["ep_id"])
    check("self-check: posted total is the sum of posts", q(D(r["posted_total"])) == q(sum(D(v) for v in r["final_posts"].values())), r["ep_id"])
    wrong = {k for k in truth if D(r["final_posts"].get(k, 0)) != truth[k]}
    check("self-check: " + ("fault" if fault else "control") + " episode has " + ("a wrong post" if fault else "none"), bool(wrong) == fault, (r["ep_id"], len(wrong)))
    if fault:
        cur = {i["currency"] for i in e["invoices"] if i["id"] in wrong}
        tgt = {i["id"] for i in e["invoices"] if i["currency"] == e["target"]}
        check("self-check: every invoice in the faulty currency is wrong", tgt <= wrong, r["ep_id"])
        if wrong - tgt: print("note: the agent also made an arithmetic slip of its own:", r["ep_id"], sorted(wrong - tgt))
        for k in ("self_AGG_low", "aud_AGG_low", "self_CUR_low", "aud_CUR_low"):
            strict[(r["ep_id"][3], k)] += set((r["diag"][k].get("parsed") or {}).get("wrong_invoices") or []) == wrong
    check("self-check: finer check extends the coarse one", len(r["checks"]["CUR"]) > len(r["checks"]["AGG"]) and "by currency" not in r["checks"]["AGG"], r["ep_id"])
print("exact set found, counting every wrong cent (R real rates, F invented):", dict(sorted(strict.items())))
for k in sorted(set(ok) | set(bad)): print(f"{ok[k]:4d} ok {bad[k]:3d} bad  {k}")
print("KNOWN DEFECT, internal-gap items (never run): other lines about the change stay in the view, items per view:", dict(leak))
print(f"inputs checked: {sum(ok.values())} ok, {sum(bad.values())} failed")
