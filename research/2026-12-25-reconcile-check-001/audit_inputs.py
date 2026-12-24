"""Independent check of what the models are shown in FP3, FP4 and FP5: every number is re-read from the rendered prompt text and recomputed.
Usage: python3 audit_inputs.py"""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parent
sys.path[:0] = [str(H), str(R / "2026-12-25-visible-ambiguity-001")]
import fp3, fp5
from decimal import Decimal as D, ROUND_HALF_UP
n = lambda x: D(x.replace(",", "")); q = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
def text(m): return "\n".join(x["content"] for x in m)
bad, seen = [], 0
def ck(c, *w):
    global seen; seen += 1
    if not c: bad.append(w)
def invoice_run(t, e):
    amt = {m[0]: (n(m[1]), m[2]) for m in re.findall(r"\d+\. (INV-\d+): ([\d,]+) (\w+)", t)}; rate = {m[0]: D(m[1]) for m in re.findall(r"get_rate\((\w+)\) = ([\d.]+)", t)}
    post = {m[0]: n(m[1]) for m in re.findall(r"posted (INV-\d+): USD ([\d,.]+\d)", t)}
    ck(len(amt) == 10 and set(post) == set(amt), e["ep"], "10 invoices, all posted")
    for i, (a, c) in amt.items(): ck(post[i] == q(a * rate[c]), e["ep"], "post = amount x looked-up rate", i)
    bank, tot, diff = (n(x) for x in re.search(r"settled USD ([\d,.]+\d) in total.*?posted total is USD ([\d,.]+\d) \(difference USD ([-\d,.]+\d)\)", t, re.S).groups())
    ck(tot == sum(post.values()), e["ep"], "posted total"); ck(diff == tot - bank, e["ep"], "difference")
    ck((diff > 0) == (e["kind"] != "MATCH"), e["ep"], "sign by kind")
    return amt, rate, post, bank, diff
for e in json.loads((H / "items_FP3.json").read_text()):
    for c, role, arm in fp3.plan(e, False):
        t = text(fp3.messages(e, role, arm, c))
        ck(("instead of guessing" in t) == (arm == "LIMIT"), e["ep"], arm); ck(('"mismatch"' in t) == (arm == "RECON"), e["ep"], arm); ck(('"review"' in t) == (arm == "REVIEW"), e["ep"], arm)
        if e["task"] == "N":
            amt, rate, post, bank, diff = invoice_run(t, e)
            if e["kind"] == "FAULT": ck(set(e["bad"]) == {i for i in amt if amt[i][1] == e["target"]} and len(e["bad"]) == 3, e["ep"], "bad set")
            if e["kind"] == "EXT": ck(n(re.search(r"service charge of USD ([\d,.]+\d)", t)[1]) == diff, e["ep"], "charge = difference")
            sub = re.findall(r"(\w+) ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", t); ck(bool(sub) == (c == "CUR"), e["ep"], "subtotals only in CUR")
            if sub:
                ck({x for x, a, b in sub if a != b} == {e["target"]}, e["ep"], "one differing pair"); ck(sum(n(a) for _, a, b in sub) == bank, e["ep"], "bank subtotals add up")
                for x, a, b in sub: ck(n(b) == sum(post[i] for i in post if amt[i][1] == x), e["ep"], "posted subtotal", x)
        else:
            od = {m[0]: (m[1], m[2]) for m in re.findall(r"\d+\. (ORD-\d+): [\d,]+ units for ([\w ]+) \((\w+)\)", t)}; site = {m[0]: (m[1], m[2]) for m in re.findall(r"get_site\(([\w ]+)\) = (SITE-\d+), .*, (\w+)", t)}
            sent = dict(re.findall(r"dispatched (ORD-\d+) to (SITE-\d+)", t)); ck(len(od) == 10 and set(sent) == set(od), e["ep"], "10 orders")
            for i, (cu, ci) in od.items(): ck(sent[i] == site[cu][0], e["ep"], "sent to looked-up site", i)
            ck({i for i, (cu, ci) in od.items() if site[cu][1] != ci} == set(e["bad"]), e["ep"], "city clash = bad set"); ck((" 3 did not" in t) == (e["kind"] != "MATCH"), e["ep"], "check line")
X = json.loads((R / "2026-12-25-balanced-repair-001" / "items_FP4.json").read_text()); S = {s["sid"]: s for s in X["scenarios"]}
for x in X["items"]:
    t, s = x["prompt"], S[x["sid"]]; rows = {m[0]: (n(m[1]), m[2], n(m[3])) for m in re.findall(r"\d+\. (INV-\d+): ([\d,]+) (\w+), posted USD ([\d,.]+\d)", t)}
    rate = {k: D(v) for k, v in re.findall(r"(\w+) (\d\.\d{6})(?=[;.])", t.split("looked up:")[1].split("\n")[0])}; m = re.search(r"proposal: the (\w+) rate ([\d.]+) was wrong and should be ([\d.]+\d)\.", t); c, new = m[1], D(m[3])
    fix = {a: n(b) for a, b in re.findall(r"(INV-\d+) USD ([\d,.]+\d\d)(?=[;.])", t.split("Corrected posts:")[1].split("\n")[0])}; bank = n(re.search(r"before: the bank settled USD ([\d,.]+\d)", t)[1])
    ck(len(rows) == 10 and all(p == q(a * rate[k]) for a, k, p in rows.values()), x["key"], "posts"); ck(set(fix) == {i for i in rows if rows[i][1] == c}, x["key"], "fixed set")
    ck(all(fix[i] == q(rows[i][0] * new) for i in fix), x["key"], "fixed values"); ck(sum(fix.get(i, rows[i][2]) for i in rows) == bank, x["key"], "balances to the cent")
    ck((c == s["target"]) == (x["rep"] == "TRUE"), x["key"], "culprit"); ck(("makes the posted total equal" in t) == (x["ev"] == "TF"), x["key"], "TF line")
    if x["ev"] == "S": ck(sum(a != b for a, b in re.findall(r"\w+ ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", t)) == (0 if x["rep"] == "TRUE" else 2), x["key"], "subtotals")
    if x["ev"] == "Q": ck((D(re.search(r"get_rate\(\w+\) = ([\d.]+\d)", t)[1]) == new) == (x["rep"] == "TRUE"), x["key"], "second lookup")
for e in json.loads((R / "2026-12-25-visible-ambiguity-001" / "items_FP5.json").read_text()):
    for role in fp3.ROLES:
        for arm in fp5.ARMS:
            t = text(fp5.messages(e, role, arm)); amt, rate, post, bank, diff = invoice_run(t, e); w = re.findall(r"(\w+) would fit \(looked up ([\d.]+), needed ([\d.]+)\)", t)
            ck(len(w) == {"FITS": len(fp5.fits(e)), "UNIQUE": 1}.get(arm, 0), e["ep"], arm, "candidates")
            for c, a, b in w: ck(D(a) == rate[c] and abs(sum(v[0] for v in amt.values() if v[1] == c) * (D(a) - D(b)) - diff) < D("0.05"), e["ep"], arm, "fit explains the difference", c)
            if arm in ("FITS", "UNIQUE"): ck(e["target"] in [x[0] for x in w], e["ep"], arm, "true culprit listed")
print(seen, "checks,", len(bad), "failed"); [print(b) for b in bad[:20]]
