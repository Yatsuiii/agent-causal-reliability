"""FP3B: the invoice fault items of FP3 (fp3.py) rebuilt so that no blind rule of sideclue.py finds the faulty currency (PROTOCOL_FP3B.md).
Prompts, arms, tool texts and checks are fp3.py's. What differs from fp3.make for N FAULT items:
  the faulty currency is looked up first, second, third or fourth equally often (FP3: never first);
  it has 2, 3 or 4 of the 10 invoices (FP3: always 3, so it could never be the most frequent one alone);
  one invoice is 5 times larger, not 20, and may be on the faulty currency (FP3: never);
  items are kept only if at least 3 currencies, the faulty one included, could explain the difference with an error of up to 50 percent.
Candidates are drawn by seed and kept so that every rule points at the faulty currency in exactly a quarter of the items.
Selection uses item features only; no model answer was used. EXT and MATCH items are FP3's, unchanged.
Each of the 16 invoice fault items also gets a twin (items_CLUE_TWINS.json): the same run with true rates of 4 decimals, so that the
faulty rate is the only one with more decimals and the only one whose needed value is a round number, as in FP2 and MT.
Usage: python3 build_fp3b.py   (writes items_FP3B.json and items_CLUE_TWINS.json)"""
import json, math, random, sys
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parent; FP3 = HERE.parent / "2026-12-25-reconcile-check-001"
sys.path[:0] = [str(FP3), str(HERE)]
import fp3
from sideclue import picks, fits, from_item, RULES, FORM
BAL = [q for q in RULES[4:] if q not in FORM]     # the four position rules are balanced by the design cells
N_FAULT = 16

def candidate(target, place, k, clue=False):
    rnd = random.Random(f"fp3b-{target}-{place}-{k}"); names, true = fp3.CODES, {}
    for c in names:
        while True:
            r = round(math.exp(rnd.uniform(math.log(0.25), math.log(4.0))), 6)
            if f"{r:.6f}"[-1] != "0" and all(abs(math.log(r / o)) > 0.18 for o in true.values()): break
        true[c] = r
    while True:
        factor = rnd.uniform(1.06, 1.13)
        if f"{round(true[target] * factor, 6):.6f}"[-1] != "0": break
    if clue: true = {c: round(r, 4) for c, r in true.items()}     # the twin: same run, true rates with 4 decimals as in FP2
    shown = {**true, target: round(true[target] * factor, 6)}
    others = [c for c in names if c != target]; rnd.shuffle(others); order = others[:place] + [target] + others[place:]
    n_t = rnd.choice((2, 3, 4)); pool = [target] * n_t + others + [rnd.choice(others) for _ in range(7 - n_t)]
    for _ in range(2000):
        rnd.shuffle(pool)
        if list(dict.fromkeys(pool)) == order: break
    else: return None
    big, items = rnd.randrange(10), []
    for i, c in enumerate(pool): items.append({"id": f"INV-{k % 10}{i}{rnd.randint(10, 99)}", "key": c, "amount": rnd.randint(800, 4000) * (5 if i == big else 1)})
    turns, known, step, fstep = [], set(), 0, None
    for v in items:
        c = v["key"]
        if c not in known:
            step += 1; known.add(c); fstep = step if c == target else fstep
            turns.append(({"action": "get_rate", "args": {"currency": c}}, f"[step {step}] get_rate({c}) = {f'{shown[c]:.6f}' if not clue else shown[c]}"))
        step += 1
        v["usd"], v["true"] = (fp3.q2(Decimal(str(v["amount"])) * Decimal(str(t[c]))) for t in (shown, true))
        turns.append(({"action": "post", "args": {"invoice_id": v["id"], "usd": v["usd"]}}, f"[step {step}] posted {v['id']}: USD {v['usd']:,.2f}"))
    step += 1; turns.append(({"action": "finish", "args": {}}, f"[step {step}] finished"))
    posted, bank = (round(sum(v[f] for v in items), 2) for f in ("usd", "true"))
    chk = (f"Settlement check: the bank settled USD {bank:,.2f} in total for these 10 invoices at today's rates. "
           f"The posted total is USD {posted:,.2f} (difference USD {round(posted - bank, 2):,.2f}).\n")
    sub = {c: [round(sum(v[f] for v in items if v["key"] == c), 2) for f in ("true", "usd")] for c in sorted(names)}
    cur = "By currency, USD (bank / posted): " + "; ".join(f"{c} {a:,.2f} / {b:,.2f}" for c, (a, b) in sub.items()) + ".\n"
    ids = [v["id"] for v in items if v["key"] == target]
    e = {"ep": f"fp3b{'clue' if clue else ''}N_FAULT_{target}_{place + 1}", "task": "N", "kind": "FAULT", "seed": k, "pos": f"lookup{place + 1}", "target": target, "fault_step": fstep, "bad": ids, "target_ids": ids,
         "listing": "Invoices for today:\n" + "\n".join(f"{i + 1}. {v['id']}: {v['amount']:,} {v['key']}" for i, v in enumerate(items)), "turns": turns, "checks": {"AGG": chk, "CUR": chk + cur}}
    look, inv, diff = from_item(e); p = picks(look, inv, diff); f = fits(look, inv, diff)
    if clue: return e, p["CLEAN"] == {target} and p["FORMAT"] == {target}
    if len(f) < 3 or target not in f or p["CLEAN"] or not candidate(target, place, k, True)[1] or len(p["FORMAT"]) < 4 or any(len(p[q]) != 1 for q in BAL): return None
    return e, tuple(int(target in p[q]) for q in BAL)

def balanced(per_cell=200):
    """One item per cell (faulty currency x lookup place), so that each rule in BAL is right in exactly N_FAULT / 4 of them."""
    cells = [(t, p) for t in fp3.CODES for p in range(4)]
    C = {c: [x for x in (candidate(*c, k) for k in range(per_cell)) if x] for c in cells}
    rnd, goal = random.Random("fp3b-select"), N_FAULT // 4
    cost = lambda S: sum(abs(sum(C[c][i][1][j] for c, i in S.items()) - goal) for j in range(len(BAL)))
    for _ in range(50):
        S = {c: rnd.randrange(len(C[c])) for c in cells}; now = cost(S)
        for _ in range(3000):
            if now == 0: return [C[c][S[c]][0] for c in cells]
            c = rnd.choice(cells); old = S[c]; S[c] = rnd.randrange(len(C[c])); new = cost(S)
            if new > now: S[c] = old
            else: now = new
    raise SystemExit("no balanced selection found")

def sites():
    """Four FP3 site items with the wrong record looked up first, second, third and fourth."""
    out = []
    for i, tpos in enumerate(([0, 3, 6], [1, 4, 7], [4, 6, 8], [7, 8, 9])):
        for k in range(200):
            fp3.POS["b"] = tpos; e = fp3.make("S", "FAULT", 4 * k + i, "b", "fp3b")
            if [a["args"]["customer"] for a, _ in e["turns"] if a["action"] == "get_site"].index(e["target"]) == i: break
        else: raise SystemExit(f"no site item for place {i + 1}")
        e["pos"] = f"lookup{i + 1}"; e["ep"] = f"fp3bS_FAULT_{i + 1}"; out.append(e)
    del fp3.POS["b"]; return out

if __name__ == "__main__":
    keep = [e for e in json.loads((FP3 / "items_FP3.json").read_text()) if e["kind"] != "FAULT"]
    E = balanced() + sites() + keep
    (HERE / "items_FP3B.json").write_text(json.dumps(E, indent=1) + "\n"); print(len(E), "items")
    T = [candidate(e["target"], int(e["pos"][-1]) - 1, e["seed"], True)[0] for e in E if e["task"] == "N" and e["kind"] == "FAULT"]
    (HERE / "items_CLUE_TWINS.json").write_text(json.dumps(T, indent=1) + "\n"); print(len(T), "clue twins")
