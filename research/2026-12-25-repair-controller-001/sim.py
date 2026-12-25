"""Generated ledgers for the controller. The true values live only here, in the case object used for scoring and by the simulated tool."""
import random
from dataclasses import dataclass
from repair_controller import Item, Lookup, Ledger, Check, money

KEYS = ("KRV", "TOLM", "MEB", "ZANQ")
CASES = ("transient", "persistent", "two_transient", "two_cancel", "fee", "slip", "rounding", "flaky", "transient_persistent",
         "moving", "transient_fee", "clean", "stated_fee", "slip_transient")


@dataclass
class Case:
    kind: str
    ledger: Ledger
    total: Check
    subs: Check
    truth: dict             # item id -> true post
    rates: dict             # true values
    bad_keys: list
    query: object           # simulated second lookup
    fallback: object        # simulated independent source (always right)


def error(ledger, truth):
    return sum(abs(i.posted - truth[i.id]) for i in ledger.items)


def make(kind, seed, n_items=10):
    rnd = random.Random(f"RC-{kind}-{seed}")
    for _ in range(10000):
        c = _make(kind, rnd, rnd.randint(10, 40) if kind == "rounding" else n_items)
        if c:
            return c
    raise RuntimeError("no case")


def _make(kind, rnd, n):
    rates = {k: round(4 ** rnd.uniform(-1, 1), 6) for k in KEYS}
    seq = list(KEYS) + [rnd.choice(KEYS) for _ in range(n - 4)]
    rnd.shuffle(seq)
    qty = [rnd.randint(800, 4000) for _ in seq]
    shown, bad = dict(rates), rnd.sample(KEYS, 2)
    off = lambda: rnd.choice((1, -1)) * rnd.uniform(0.06, 0.13)
    vol = {k: sum(q for q, s in zip(qty, seq) if s == k) for k in KEYS}
    if kind in ("transient", "persistent", "flaky", "moving", "transient_fee", "slip_transient"):
        bad = bad[:1]
    elif kind not in ("two_transient", "two_cancel", "transient_persistent"):
        bad = []
    for k in bad:
        shown[k] = round(rates[k] * (1 + off()), 6)
    if kind == "two_cancel":
        a, b = bad
        shown[b] = round(rates[b] - (shown[a] - rates[a]) * vol[a] / vol[b], 6)
        if not 0.7 <= shown[b] / rates[b] <= 1.3:
            return None
    log, idx, items, truth = [], {}, [], {}
    for j, (k, q) in enumerate(zip(seq, qty)):
        if k not in idx:
            idx[k] = len(log)
            log.append(Lookup(k, shown[k]))
        iid = f"INV-{j:02d}"
        truth[iid] = money(q, rates[k])
        items.append(Item(iid, k, q, money(q, shown[k]), idx[k]))
    if kind in ("slip", "slip_transient"):
        j = rnd.randrange(n)
        slip = rnd.choice((1.0, -1.0, 9.0, 90.0, -270.0, 900.0))
        i = items[j]
        items[j] = Item(i.id, i.key, i.qty, round(i.posted + slip, 2), i.source)
    sub = {k: round(sum(truth[i.id] for i in items if i.key == k), 2) for k in KEYS}
    total = round(sum(truth.values()), 2)
    if kind == "rounding":      # the bank adds unrounded amounts and rounds once
        sub = {k: money(vol[k], rates[k]) for k in KEYS}
        total = round(sum(vol[k] * rates[k] for k in KEYS), 2)
    fee = round(rnd.uniform(40, 900), 2) if "fee" in kind else 0.0
    total = round(total - fee, 2)
    stated = fee if kind == "stated_fee" else 0.0
    ledger = Ledger(tuple(items), tuple(log))
    if kind == "two_cancel" and abs(ledger.total() - total) > 0.05:
        return None
    moved = {k: round(rates[k] * (1 + rnd.choice((1, -1)) * rnd.uniform(0.001, 0.01)), 6) for k in KEYS}

    def query(k):
        if kind == "persistent" or (kind == "transient_persistent" and k == bad[1]):
            return shown[k]
        if kind == "flaky" and rnd.random() < 0.2:
            return round(rates[k] * (1 + off()), 6)
        return moved[k] if kind == "moving" else rates[k]

    return Case(kind, ledger, Check(total, None, stated), Check(total, sub, stated), truth, rates, bad, query, lambda k: rates[k])


def smallest_change(ledger, check):
    """Baseline: blame the tool result that needs the smallest change and write the value that closes the total."""
    from repair_controller import candidates
    c = min(candidates(ledger, check), key=lambda c: abs(c.change), default=None)
    if c is None:
        return ledger
    return ledger.with_posts({i.id: money(i.qty, c.implied) for i in ledger.items if i.source == c.source})
