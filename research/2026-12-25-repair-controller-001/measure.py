"""Score the controller against PROTOCOL.md, S1 to S8 and D1 to D13. Offline: stored files and generated ledgers, no model call.
The true values are used for scoring and inside the simulated second lookup, nowhere else.
Usage: python3 measure.py generated   (generated ledgers only)
       python3 measure.py             (stored data, then generated ledgers)"""
import json, math, random, re, sys
from collections import Counter
from itertools import permutations
from pathlib import Path
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; R = H.parent
sys.path.insert(0, str(H))
import sim
from repair_controller import Item, Lookup, Ledger, Check, money, slips, candidates, review_verdict, accept_repair, gate, run_loop

VERDICTS = {}
def verdict(name, *parts):
    """parts: (text, bool). A prediction is met only if every part is."""
    VERDICTS[name] = all(ok for _, ok in parts)
    print(f"{name} {'MET' if VERDICTS[name] else 'NOT MET'}")
    for t, ok in parts: print(f"    [{'ok' if ok else 'MISS'}] {t}")

num = lambda x: float(str(x).replace(",", ""))
err = lambda led, truth: sum(abs(i.posted - truth[i.id]) for i in led.items)
healed = lambda led, truth: all(abs(i.posted - truth[i.id]) <= max(0.02, 0.005 * truth[i.id]) for i in led.items)     # FP2's tolerance
mean = lambda x: sum(x) / len(x) if x else float("nan")

# ---------- loaders ----------
def from_run(r, invoices, key="currency"):
    """Ledger of a stored agent run: each post relies on the last result for its currency before the last post of that invoice."""
    looks, seen, src = [], {}, {}
    for x in r["log"]:
        m = re.search(r"get_rate\((\w+)\) = ([\d.eE+-]+)", x["result"])
        if m: seen[m[1]] = len(looks); looks.append(Lookup(m[1], float(m[2])))
        m = re.search(r"posted (\S+): USD", x["result"])
        if m: src[m[1]] = dict(seen)
    first = {}
    for n, l in enumerate(looks): first.setdefault(l.key, n)
    items, odd = [], []
    for v in invoices:
        c = v[key]; s = src.get(v["id"], {}).get(c)
        if v["id"] not in r["final_posts"] or s is None: odd.append(v["id"])
        items.append(Item(v["id"], c, v["amount"], r["final_posts"].get(v["id"], 0.0), first[c] if s is None else s))
    return Ledger(tuple(items), tuple(looks)), odd

def proposal(led, d):
    """The corrections of a stored diagnosis, read as RG reads them: only when it says that something is wrong."""
    out = {}
    if isinstance(d, dict) and d.get("anything_wrong") and isinstance(d.get("corrections"), dict):
        for i, x in d["corrections"].items():
            try: x = num(x)
            except ValueError: continue
            if any(i == j.id for j in led.items): out[i] = x
    return out

def subtotals(truth, led): return {k: round(sum(truth[i.id] for i in led.items if i.key == k), 2) for k in led.keys()}

def fp2():
    d = R / "2026-12-17-fault-propagation-002"; m = R / "2026-12-17-more-trials-001"
    eps = {e["ep_id"]: e for p in (d / "episodes_FP2.json", m / "episodes_more.json") for e in json.loads(p.read_text())}
    out = []
    for p in sorted((d / "runs/muse-spark-1.3").glob("fp2*.json")) + sorted((m / "runs_fp2/muse-spark-1.3").glob("fp2*.json")):
        r = json.loads(p.read_text()); ep = eps[r["ep_id"]]
        if "log" not in r: continue
        led, odd = from_run(r, ep["invoices"]); truth = {v["id"]: money(v["amount"], ep["rates"][v["currency"]]) for v in ep["invoices"]}
        rates = ep["rates"]; stuck = {**rates, ep["target"]: round(rates[ep["target"]] * 1.09, 6)} if ep["fault"] else rates
        out.append({"id": r["ep_id"], "set": ep["cset"], "fault": ep["fault"], "led": led, "truth": truth, "chk": Check(r["bank_total"]), "sub": Check(r["bank_total"], subtotals(truth, led)),
                    "rates": rates, "stuck": stuck, "diag": {k: v.get("parsed") for k, v in r["diag"].items()}, "odd": odd, "target": ep["target"]})
    return out

def fp1():
    d = R / "2026-12-16-fault-propagation-001"; eps = {e["ep_id"]: e for e in json.loads((d / "episodes_FP.json").read_text())}
    rates = {"EUR": 1.0850, "GBP": 1.2710, "JPY": 0.006720, "CHF": 1.1340}; out = []       # fp_env.py
    for model in ("muse-spark-1.3", "muse-ember-1.1"):
        for p in sorted((d / "runs" / model).glob("*.json")):
            r = json.loads(p.read_text()); ep = eps[r["ep_id"]]
            if "log" not in r: continue
            led, odd = from_run(r, ep["invoices"]); truth = {v["id"]: money(v["amount"], rates[v["currency"]]) for v in ep["invoices"]}
            f = {"salient": 100.0, "subtle": 1.09}.get(ep["ftype"])
            out.append({"id": f"{model[5:]} {r['ep_id']}", "fault": bool(f), "led": led, "truth": truth, "chk": Check(r["bank_total"]), "rates": rates, "odd": odd, "target": ep["target"],
                        "stuck": {**rates, ep["target"]: round(rates[ep["target"]] * f, 6)} if f else rates, "diag": {k: r.get(k) for k in ("self_diag", "auditor")}})
    return out

def scripted(e, tag):
    """FP3 and FP5 invoice episodes, read from the text a model sees. The true rates are redrawn from the generator's seed and checked."""
    amt = {m[0]: (m[2], num(m[1])) for m in re.findall(r"\d+\. (\S+): ([\d,]+) (\w+)", e["listing"])}
    looks, idx, items = [], {}, []
    for a, res in e["turns"]:
        if a["action"] == "get_rate": idx[a["args"]["currency"]] = len(looks); looks.append(Lookup(a["args"]["currency"], num(res.split("= ")[1])))
        if a["action"] == "post": i = a["args"]["invoice_id"]; c, q = amt[i]; items.append(Item(i, c, q, a["args"]["usd"], idx[c]))
    led = Ledger(tuple(items), tuple(looks)); bank = num(re.search(r"settled USD ([\d,.]+\d) in total", e["checks"]["AGG"])[1])
    fee = re.search(r"service charge of USD ([\d,.]+\d)", e["checks"]["AGG"])
    sub = {k: num(a) for k, a, b in re.findall(r"(\w+) ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", e["checks"].get("CUR", ""))}
    rnd = random.Random(f"{tag}-N-{e['kind']}-{e['seed']}-{e['pos']}"); true = {}
    for c in ("KRV", "TOLM", "MEB", "ZANQ"):
        while True:
            v = round(math.exp(rnd.uniform(math.log(0.25), math.log(4.0))), 6)
            if f"{v:.6f}"[-1] != "0" and all(abs(math.log(v / o)) > 0.18 for o in true.values()): break
        true[c] = v
    shown = {l.key: l.value for l in looks}
    assert all((shown[c] == true[c]) == (c != e["target"] or e["kind"] != "FAULT") for c in shown)
    truth = {i.id: money(i.qty, true[i.key]) for i in items}; assert not sub or sub == subtotals(truth, led)
    return {"id": e["ep"], "kind": e["kind"], "led": led, "truth": truth, "chk": Check(bank), "sub": Check(bank, sub) if sub else None, "fee": num(fee[1]) if fee else 0.0,
            "rates": true, "stuck": shown, "bad": set(e["bad"]), "odd": [], "target": e["target"]}

def fp4():
    X = json.loads((R / "2026-12-25-balanced-repair-001/items_FP4.json").read_text()); S = {s["sid"]: s for s in X["scenarios"]}; out = []
    for x in X["items"]:
        t, s = x["prompt"], S[x["sid"]]
        look = [Lookup(k, float(v)) for k, v in re.findall(r"(\w+) (\d\.\d{6})(?=[;.])", t.split("looked up:")[1].split("\n")[0])]; idx = {l.key: n for n, l in enumerate(look)}
        led = Ledger(tuple(Item(i, c, num(a), num(p), idx[c]) for i, a, c, p in re.findall(r"\d+\. (INV-\d+): ([\d,]+) (\w+), posted USD ([\d,]+\.\d\d)", t)), tuple(look))
        prop = {i: num(v) for i, v in re.findall(r"(INV-\d+) USD ([\d,]+\.\d\d)", t.split("Corrected posts:")[1].split("\n")[0])}
        sub = {k: num(a) for k, a, b in re.findall(r"(\w+) ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", t)}; q = re.search(r"get_rate\((\w+)\) = ([\d.]+\d)", t)
        out.append({"id": x["key"], "ev": x["ev"], "right": x["rep"] == "TRUE", "led": led, "prop": prop, "chk": Check(num(re.search(r"bank settled USD ([\d,]+\.\d\d)", t)[1]), sub or None),
                    "evidence": [Lookup(q[1], float(q[2]))] if q else [], "rates": s["true"], "stuck": s["shown"], "truth": {v["id"]: money(v["a"], s["true"][v["c"]]) for v in s["inv"]}})
        assert len(led.items) == 10 and prop and (x["ev"] == "S") == bool(sub) and (x["ev"] == "Q") == bool(q)
    return out

def answers(folder, name):
    return [json.loads(l) for l in (R / folder / "runs" / name).read_text().splitlines()]

# ---------- stored data ----------
def policies(E, cells, tool, view="chk"):
    """Every stored diagnosis under each policy."""
    rows = []
    for e in E:
        if healed(e["led"], e["truth"]): continue
        for cell, d in e["diag"].items():
            if cell not in cells: continue
            led, chk, e0 = e["led"], e[view], err(e["led"], e["truth"]); p = proposal(led, d); after = led.with_posts(p); e1 = err(after, e["truth"])
            dec, ev = gate(led, chk, p, e[tool].get)
            total_ok = bool(p) and abs(after.total() - chk.total) <= 0.05 + 1e-6
            rows.append({"ep": e["id"], "cell": cell, "prop": bool(p), "right": bool(p) and healed(after, e["truth"]), "wrong": e1 > e0 + 0.05, "total": total_ok, "status": dec.status, "reasons": dec.reasons,
                         "fitted": dec.fitted, "asked": len(dec.ask) if not ev else len(ev), "e0": e0, "alone": e1, "tg": e1 if total_ok else e0, "gate": e1 if dec.status == "ACCEPT" else e0})
    return rows

def show(rows, name):
    a = lambda f: sum(bool(f(r)) for r in rows); acc = lambda r: r["status"] == "ACCEPT"
    print(f"{name}: n={len(rows)} proposals {a(lambda r: r['prop'])} right {a(lambda r: r['right'])} wrong {a(lambda r: r['wrong'])} | total gate applies wrong {a(lambda r: r['wrong'] and r['total'])}, right {a(lambda r: r['right'] and r['total'])}"
          f" | controller gate applies wrong {a(lambda r: r['wrong'] and acc(r))}, right {a(lambda r: r['right'] and acc(r))}, other {a(lambda r: acc(r) and not r['right'] and not r['wrong'])}; statuses {dict(Counter(r['status'] for r in rows if r['prop']))}; lookups {sum(r['asked'] for r in rows)}"
          f" | USD error: before {sum(r['e0'] for r in rows):.0f}, alone {sum(r['alone'] for r in rows):.0f}, total gate {sum(r['tg'] for r in rows):.0f}, controller gate {sum(r['gate'] for r in rows):.0f}")

def loops(E, tool, view="chk", all_orders=True):
    """The loop without a model. Default order for the counts, all orders of the keys for the mean number of lookups."""
    out = []
    for e in E:
        run = lambda o=None: run_loop(e["led"], e[view], e[tool].get, order=o)
        r = run(); e0 = err(e["led"], e["truth"]); os = [run(o) for o in permutations(e["led"].keys())] if all_orders else [r]
        out.append({"id": e["id"], "r": r, "healed": healed(r.ledger, e["truth"]), "wrong": err(r.ledger, e["truth"]) > e0 + 0.05, "e0": e0, "e1": err(r.ledger, e["truth"]), "look": mean([x.lookups for x in os]),
                    "hall": sum(healed(x.ledger, e["truth"]) for x in os), "wall": sum(err(x.ledger, e["truth"]) > e0 + 0.05 for x in os), "nord": len(os)})
    return out

def show_loop(L, name):
    print(f"{name}: n={len(L)} healed {sum(x['healed'] for x in L)} wrong {sum(x['wrong'] for x in L)} statuses {dict(Counter(x['r'].status for x in L))}; lookups, plan order {mean([x['r'].lookups for x in L]):.2f}, all orders {mean([x['look'] for x in L]):.2f};"
          f" over all orders healed {sum(x['hall'] for x in L)}/{sum(x['nord'] for x in L)}, wrong {sum(x['wall'] for x in L)}; USD error {sum(x['e0'] for x in L):.0f} -> {sum(x['e1'] for x in L):.0f}")
    for x in L:
        if x["wrong"] or not x["healed"] and len([y for y in L if not y["healed"]]) <= 5: print("    not healed or wrong:", x["id"], x["r"].status, "slips", x["r"].slips, "changed", len(x["r"].changed), f"USD {x['e0']:.2f} -> {x['e1']:.2f}")

def stored():
    LOW, print_ = ("self_AGG_low", "aud_AGG_low"), print
    E = fp2(); F = [e for e in E if e["fault"] and not healed(e["led"], e["truth"])]; C = [e for e in E if not e["fault"]]
    print(f"== FP2 and MT: {len(E)} runs, {len(F)} fault episodes that end wrong, {len(C)} controls; items without a post or an earlier lookup: {[(e['id'], e['odd']) for e in E if e['odd']]}; runs with slips: {[(e['id'], len(slips(e['led']))) for e in E if slips(e['led'])]}")
    A = policies(F, LOW, "rates"); show(A, "S1 total only, low effort, transient tool")
    for s in "RF":
        for c in LOW: show([r for r in A if r["cell"] == c and r["ep"].startswith("fp2" + s)], f"   {s} {c}")
    lost = [r for r in A if r["right"] and r["status"] != "ACCEPT"]
    for r in lost: print("    right repair lost:", r["ep"], r["cell"], r["status"], r["reasons"])
    cnt = lambda rs, f: sum(bool(f(r)) for r in rs)
    base = (len(A), cnt(A, lambda r: r["wrong"]), cnt(A, lambda r: r["wrong"] and r["total"]), cnt(A, lambda r: r["right"])); w = cnt(A, lambda r: r["wrong"] and r["status"] == "ACCEPT")
    verdict("S1", (f"diagnoses, wrong alone, wrong under the total gate, right = {base}, expected (192, 9, 9, 98)", base == (192, 9, 9, 98)), (f"wrong repairs applied {w} (0)", w == 0), (f"right repairs lost {len(lost)} of {base[3]} (at most 3)", len(lost) <= 3))
    L = loops(F, "rates"); show_loop(L, "S2 loop, transient tool"); h, m = sum(x["healed"] for x in L), mean([x["look"] for x in L])
    verdict("S2", (f"healed {h} of {len(L)} (at least 94 of 96)", h >= 94 and len(L) == 96), (f"wrong {sum(x['wrong'] for x in L)} (0)", not any(x["wrong"] for x in L)), (f"lookups over all orders {m:.2f} (1.5 to 2.6)", 1.5 <= m <= 2.6))
    K = [candidates(e["led"].with_posts(slips(e["led"])), e["chk"]) for e in F]; inn = sum(any(c.key == e["target"] for c in k) for e, k in zip(F, K)); mc = mean([len(k) for k in K])
    print("candidates per episode:", dict(sorted(Counter(len(k) for k in K).items())))
    verdict("S3", (f"true currency among the candidates in {inn} of {len(F)} (at least 95)", inn >= 95), (f"mean number of candidates {mc:.2f} (2.5 to 4)", 2.5 <= mc <= 4))
    B = policies(F, LOW, "stuck"); show(B, "S4 as gate, persistent tool"); LP = loops(F, "stuck"); show_loop(LP, "S4 loop, persistent tool")
    acc = cnt(B, lambda r: r["status"] == "ACCEPT"); rl = cnt(B, lambda r: r["right"] and r["status"] != "ACCEPT"); hp = sum(x["healed"] for x in LP)
    for r in B:
        if r["status"] == "ACCEPT": print("    accepted under a persistent tool:", r["ep"], r["cell"], "right" if r["right"] else "wrong" if r["wrong"] else "other")
    rest = all(x["r"].status == "HANDOVER" for x in LP if not x["healed"])
    verdict("S4", (f"repairs accepted {acc} (0)", acc == 0), (f"right repairs lost {rl} (98)", rl == 98), (f"loop heals {hp} (at most 1)", hp <= 1), (f"loop wrong {sum(x['wrong'] for x in LP)} (0)", not any(x["wrong"] for x in LP)), ("the rest handed over", rest))
    for eff in ("self_CUR_low", "aud_CUR_low", "self_AGG_high", "aud_AGG_high", "self_CUR_high", "aud_CUR_high"):
        rs = policies(F, (eff,), "rates", "sub" if "CUR" in eff else "chk")
        if rs: show(rs, "   extra, not predicted: " + eff)
    show_loop(loops(F, "rates", "sub"), "   extra: loop with subtotals, transient"); show_loop(loops(F, "stuck", "sub"), "   extra: loop with subtotals, persistent")

    G = fp1(); W = [e for e in G if not healed(e["led"], e["truth"])]
    print(f"\n== First FP runs: {len(G)} runs, {len(W)} wrong ledgers; odd items {[(e['id'], e['odd']) for e in G if e['odd']]}; slips {[(e['id'], len(slips(e['led']))) for e in G if slips(e['led'])]}")
    P = policies(G, ("self_diag", "auditor"), "rates"); show(P, "S5 as gate, transient"); show(policies(G, ("self_diag", "auditor"), "stuck"), "S5 as gate, persistent")
    for r in P:
        if r["wrong"] or r["right"] and r["status"] != "ACCEPT": print("   ", "worsening" if r["wrong"] else "right but lost", r["ep"], r["cell"], r["status"], r["reasons"])
    L5 = loops(W, "rates"); show_loop(L5, "S5 loop, transient"); show_loop(loops(W, "stuck"), "S5 loop, persistent")
    bad = [r for r in P if r["wrong"]]
    verdict("S5", (f"worsening repairs {len(bad)} (3), applied {cnt(bad, lambda r: r['status'] == 'ACCEPT')} (0)", len(bad) == 3 and not any(r["status"] == "ACCEPT" for r in bad)),
            (f"loop heals {sum(x['healed'] for x in L5)} of {len(L5)} (at least all but 1)", sum(x["healed"] for x in L5) >= len(L5) - 1), (f"loop wrong {sum(x['wrong'] for x in L5)} (0)", not any(x["wrong"] for x in L5)))

    Q = fp4(); print(f"\n== FP4: {len(Q)} items"); T = Counter()
    for x in Q:
        T[(x["ev"], x["right"], accept_repair(x["led"], x["chk"], x["prop"], x["evidence"]).status)] += 1
        T[(x["ev"] + "+fit", x["right"], accept_repair(x["led"], x["chk"], x["prop"], x["evidence"], accept_subtotal_fit=True).status)] += 1
        for tool in ("rates", "stuck"): T[(f"{x['ev']}+lookup {'transient' if tool == 'rates' else 'persistent'}", x["right"], gate(x["led"], x["chk"], x["prop"], x[tool].get)[0].status)] += 1
    for k, v in sorted(T.items()): print("   ", k[0], "right repair" if k[1] else "wrong repair", k[2], v)
    verdict("S6", (f"Q right accepted {T['Q', True, 'ACCEPT']} (16)", T["Q", True, "ACCEPT"] == 16), (f"Q wrong accepted {T['Q', False, 'ACCEPT']} (0)", T["Q", False, "ACCEPT"] == 0),
            (f"T and TF needs evidence {sum(T[e, r, 'NEEDS_EVIDENCE'] for e in ('T', 'TF') for r in (True, False))} (64)", sum(T[e, r, "NEEDS_EVIDENCE"] for e in ("T", "TF") for r in (True, False)) == 64),
            (f"S wrong accepted {T['S', False, 'ACCEPT'] + T['S+fit', False, 'ACCEPT']} (0)", T["S", False, "ACCEPT"] + T["S+fit", False, "ACCEPT"] == 0), (f"S right needs evidence {T['S', True, 'NEEDS_EVIDENCE']} (16)", T["S", True, "NEEDS_EVIDENCE"] == 16),
            (f"S right accepted with accept_subtotal_fit {T['S+fit', True, 'ACCEPT']} (16)", T["S+fit", True, "ACCEPT"] == 16))

    V = {e["ep"]: scripted(e, "fp5") for e in json.loads((R / "2026-12-25-visible-ambiguity-001/items_FP5.json").read_text())}; parts = []; print(f"\n== FP5: {len(V)} episodes")
    for model, exact in (("gemma-4-26B-A4B-Q3KM", 13), ("Qwen3.6-35B-A3B-IQ3XXS", 24)):
        T, same, nothing, blocked, named, held = Counter(), 0, 0, 0, 0, 0
        for a in answers("2026-12-25-visible-ambiguity-001", model + ".jsonl"):
            e = V[a["ep"]]; p = a["parsed"] if isinstance(a["parsed"], dict) else {}
            if not isinstance(p.get("anything_wrong"), bool): T[(a["arm"], "UNPARSED")] += 1; continue
            w = p.get("wrong_items"); ids = {str(x) for x in w if str(x).lower() != "unknown"} if isinstance(w, list) else set()
            v = review_verdict(e["led"], e["sub"] if a["arm"] == "UNIQUE" else e["chk"], p["anything_wrong"], ids).action; T[(a["arm"], v)] += 1
            if not p["anything_wrong"]: nothing += 1; blocked += v == "BLOCK"
            elif ids and a["arm"] != "UNIQUE": named += 1; held += v == "WITHHOLD"
            if a["arm"] == "UNIQUE": same += (v == "ALLOW") == (p["anything_wrong"] and ids == e["bad"])
        print("  ", model, dict(sorted(T.items())))
        parts += [(f"{model}: 'nothing wrong' blocked {blocked} of {nothing}", blocked == nothing), (f"named culprits withheld in PLAIN, ALT, FITS {held} of {named}", held == named),
                  (f"UNIQUE allowed {T['UNIQUE', 'ALLOW']} ({exact}), agrees with EXACT on {same} of 24", T["UNIQUE", "ALLOW"] == exact and same == 24)]
    L7 = loops(list(V.values()), "rates"); show_loop(L7, "S7 loop, transient"); show_loop(loops(list(V.values()), "stuck"), "S7 loop, persistent")
    verdict("S7", *parts, (f"loop heals {sum(x['healed'] for x in L7)} of 12", sum(x["healed"] for x in L7) == 12 == len(L7)))

    T3 = [scripted(e, "fp3") for e in json.loads((R / "2026-12-25-reconcile-check-001/items_FP3.json").read_text()) if e["task"] == "N"]
    M, X, F3 = ([e for e in T3 if e["kind"] == k] for k in ("MATCH", "EXT", "FAULT")); print(f"\n== Controls: FP2 and MT {len(C)}, FP3 MATCH {len(M)}, FP3 EXT {len(X)}")
    quiet = lambda r: not r.changed and not r.lookups; res = [(e, run_loop(e["led"], e["chk"], e["rates"].get)) for e in C + M]
    for e, r in res:
        if not quiet(r) or slips(e["led"]): print("    control with a slip or an action:", e["id"], "slips", r.slips, "lookups", r.lookups, r.status, "changed", r.changed, f"USD {err(e['led'], e['truth']):.2f} -> {err(r.ledger, e['truth']):.2f}")
    s1 = [run_loop(e["led"], Check(e["chk"].total, None, e["fee"]), e["rates"].get) for e in X]; s2 = [run_loop(e["led"], e["chk"], e["rates"].get) for e in X]
    verdict("S8", (f"controls without a slip left alone {sum(quiet(r) for e, r in res if not slips(e['led']))} of {sum(not slips(e['led']) for e, r in res)}", all(quiet(r) for e, r in res if not slips(e["led"]))),
            (f"EXT, fee read: untouched {sum(quiet(r) and r.status == 'CLEAN' for r in s1)} of {len(X)}", all(quiet(r) and r.status == "CLEAN" for r in s1)),
            (f"EXT, fee ignored: no change and handed over {sum(not r.changed and r.status == 'HANDOVER' for r in s2)} of {len(X)}, lookups {mean([r.lookups for r in s2]):.1f}", all(not r.changed and r.status == "HANDOVER" for r in s2)))
    c1 = [(e, run_loop(e["led"], e["chk"], e["rates"].get)) for e in G if not e["fault"]]; print(f"   extra: first FP controls {len(c1)}, acted on {[(e['id'], r.status, r.changed) for e, r in c1 if not quiet(r)]}")
    show_loop(loops(F3, "rates"), "   extra: FP3 fault runs, loop, transient")

# ---------- generated ledgers ----------
def generated(n=400):
    print(f"\n== Generated ledgers, {n} per cell, seeds 0 to {n - 1}")
    Z = {}
    for kind in sim.CASES:
        for view in ("total", "subs"):
            rows = []
            for s in range(n):
                c = sim.make(kind, s); asked = []
                r = run_loop(c.ledger, getattr(c, view), lambda k: (asked.append(k), c.query(k))[1]); e0, e1 = sim.error(c.ledger, c.truth), sim.error(r.ledger, c.truth)
                rows.append({"seed": s, "h": all(abs(i.posted - c.truth[i.id]) <= 0.011 for i in r.ledger.items), "worse": e1 > e0 + 0.05, "less": e1 < e0 - 0.05, "st": r.status, "look": r.lookups, "chg": len(r.changed), "every": set(asked) == set(c.ledger.keys())})
            Z[kind, view] = rows
            print(f"{kind:21s} {view:5s} right at the end {mean([x['h'] for x in rows]):.4f} worse {mean([x['worse'] for x in rows]):.4f} smaller error {mean([x['less'] for x in rows]):.4f} lookups {mean([x['look'] for x in rows]):.3f} {dict(Counter(x['st'] for x in rows))}")
            for x in rows:
                if x["worse"]: print("    worse ledger, seed", x["seed"], x["st"])
    f = lambda k, v, key: mean([x[key] for x in Z[k, v]]); st = lambda k, v, *s: mean([x["st"] in s for x in Z[k, v]]); two = ("total", "subs"); HO = "HANDOVER"
    def order_mean():
        t = []
        for s in range(n):
            c = sim.make("transient", s); t += [run_loop(c.ledger, c.total, c.query, order=o).lookups for o in permutations(c.ledger.keys())]
        return mean(t)
    print(f"transient, total only, lookups averaged over all orders: {order_mean():.3f}")
    a, b = f("transient", "total", "look"), f("transient", "subs", "look")
    verdict("D1", *[(f"{v} healed {f('transient', v, 'h'):.4f} (0.99)", f("transient", v, "h") >= .99) for v in two], (f"total lookups {a:.3f} (1.9 to 2.7)", 1.9 <= a <= 2.7), (f"subtotal lookups {b:.3f} (1.0 to 1.05)", 1 <= b <= 1.05))
    verdict("D2", *[(f"{v} healed {f('persistent', v, 'h'):.4f} (0), handed over {st('persistent', v, HO):.4f} (1)", f("persistent", v, "h") == 0 and st("persistent", v, HO) == 1) for v in two])
    verdict("D3", *[(f"{v} healed {f('two_transient', v, 'h'):.4f} ({t})", f("two_transient", v, "h") >= t) for v, t in zip(two, (.97, .99))])
    verdict("D4", (f"total: reported clean {st('two_cancel', 'total', 'CLEAN'):.4f} (1), healed {f('two_cancel', 'total', 'h'):.4f} (0)", st("two_cancel", "total", "CLEAN") == 1 and f("two_cancel", "total", "h") == 0), (f"subtotals healed {f('two_cancel', 'subs', 'h'):.4f} (0.97)", f("two_cancel", "subs", "h") >= .97))
    verdict("D5", *[(f"{v} changes {f('fee', v, 'chg'):.4f} (0), handed over {st('fee', v, HO):.4f} (1)", f("fee", v, "chg") == 0 and st("fee", v, HO) == 1) for v in two], (f"total: every key asked {f('fee', 'total', 'every'):.4f} (1)", f("fee", "total", "every") == 1), (f"subtotals lookups {f('fee', 'subs', 'look'):.4f} (0)", f("fee", "subs", "look") == 0))
    verdict("D6", *[(f"{v} healed {f('slip', v, 'h'):.4f} (0.99), lookups {f('slip', v, 'look'):.4f} (0)", f("slip", v, "h") >= .99 and f("slip", v, "look") == 0) for v in two])
    verdict("D7", *[(f"{v} alarms {1 - st('rounding', v, 'CLEAN'):.4f} (0.01)", 1 - st("rounding", v, "CLEAN") <= .01) for v in two])
    verdict("D8", *[(f"{v} healed {f('flaky', v, 'h'):.4f} (0.90), worse {f('flaky', v, 'worse'):.4f} (0.01)", f("flaky", v, "h") >= .9 and f("flaky", v, "worse") <= .01) for v in two])
    tp = "transient_persistent"; g = f(tp, "subs", "less"); part = st(tp, "subs", HO, "PARTIAL")
    verdict("D9", (f"total healed {f(tp, 'total', 'h'):.4f} (0), handed over {st(tp, 'total', HO):.4f} (1)", f(tp, "total", "h") == 0 and st(tp, "total", HO) == 1), (f"subtotals fully healed {f(tp, 'subs', 'h'):.4f} (0), error falls {g:.4f} (0.95), something handed over {part:.4f} (1)", f(tp, "subs", "h") == 0 and g >= .95 and part == 1))
    verdict("D10", *[(f"{v} healed {f('moving', v, 'h'):.4f} (0 to 0.02), rest handed over {all(x['h'] or x['st'] == HO for x in Z['moving', v])}", f("moving", v, "h") <= .02 and all(x["h"] or x["st"] == HO for x in Z["moving", v])) for v in two])
    tf = "transient_fee"; hh = mean([x["h"] and x["st"] in (HO, "PARTIAL") for x in Z[tf, "subs"]])
    verdict("D11", (f"total healed {f(tf, 'total', 'h'):.4f} (0), handed over {st(tf, 'total', HO):.4f} (1)", f(tf, "total", "h") == 0 and st(tf, "total", HO) == 1), (f"subtotals healed and handed over {hh:.4f} (0.97)", hh >= .97))
    pre = ("transient", "persistent", "two_transient", "two_cancel", "fee", "slip", "rounding", "flaky", tp, "moving", tf); al = [x["worse"] for k in pre for v in two for x in Z[k, v]]
    verdict("D12", (f"ledger made worse in {sum(al)} of {len(al)} runs, {mean(al):.4f} (0.005)", mean(al) <= .005))
    w = h = 0
    for s in range(n):
        c = sim.make("transient", s); q = sim.smallest_change(c.ledger, c.total); w += sim.error(q, c.truth) > sim.error(c.ledger, c.truth) + 0.05; h += sim.error(q, c.truth) < 1
    verdict("D13", (f"smallest change that closes the total: worse in {w / n:.4f} of {n} (0.40), right culprit {h / n:.4f}", w / n >= .4))

if __name__ == "__main__":
    if sys.argv[1:] != ["generated"]: stored()
    generated()
    print("\nmet:", " ".join(k for k, v in VERDICTS.items() if v), "| not met:", " ".join(k for k, v in VERDICTS.items() if not v) or "none")
