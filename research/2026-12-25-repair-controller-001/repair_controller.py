"""Code-side checks for agent self-repair. Standard library only.

Setting: an agent writes items to a ledger. Each post is quantity times a value that came from a tool, and several items
can share one tool result. A later check gives the total that should have been posted, or subtotals per key.
Nothing here takes the true values. Evidence must be values returned by a tool, never values quoted from a model's text.
"""
from dataclasses import dataclass, field, replace
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations, product
from math import log2, inf, isfinite

CENT = Decimal("0.01")
POST_TOL = 0.011        # one cent of slack when comparing a post with quantity times value


def money(qty, value):
    return float((Decimal(str(qty)) * Decimal(str(value))).quantize(CENT, rounding=ROUND_HALF_UP))


def usable(v):
    """A tool result the controller may compute with: a finite positive number."""
    return isinstance(v, (int, float, Decimal)) and not isinstance(v, bool) and isfinite(v) and v > 0


def tolerance(n_items):
    """Rounding room of a sum over n posts: half a cent per post, at least 5 cents."""
    return max(0.05, 0.005 * n_items) + 1e-6


@dataclass(frozen=True)
class Item:
    id: str
    key: str            # what was looked up (currency)
    qty: float
    posted: float
    source: int         # index into Ledger.lookups: the tool result the post relied on


@dataclass(frozen=True)
class Lookup:
    key: str
    value: float


@dataclass(frozen=True)
class Ledger:
    items: tuple
    lookups: tuple      # every logged tool result, in order

    def __post_init__(self):
        if len({i.id for i in self.items}) != len(self.items):
            raise ValueError("item ids must be unique")
        if any(not 0 <= i.source < len(self.lookups) or self.lookups[i.source].key != i.key for i in self.items):
            raise ValueError("every item must point at a logged result for its own key")

    def total(self, key=None):
        return sum(i.posted for i in self.items if key is None or i.key == key)

    def keys(self):
        return list(dict.fromkeys(i.key for i in self.items))

    def posts(self):
        return {i.id: i.posted for i in self.items}

    def with_posts(self, posts):
        return replace(self, items=tuple(replace(i, posted=posts.get(i.id, i.posted)) for i in self.items))


@dataclass(frozen=True)
class Check:
    total: float
    subtotals: dict = None
    stated: float = 0.0     # amount the check itself says was taken off the total for an outside reason

    def gap(self, ledger, key=None):
        """What is missing from the ledger (negative: posted too much)."""
        if key is None:
            return self.total + self.stated - ledger.total()
        return self.subtotals[key] - ledger.total(key)

    def open_keys(self, ledger):
        """Keys whose subtotal does not match. A key without a subtotal is not reported here."""
        return [k for k in ledger.keys() if k in (self.subtotals or {})
                and abs(self.gap(ledger, k)) > tolerance(sum(i.key == k for i in ledger.items))]

    def total_open(self, ledger):
        return abs(self.gap(ledger)) > tolerance(len(ledger.items))

    def is_open(self, ledger):
        return self.total_open(ledger) or bool(self.open_keys(ledger))


# ---------- 1. slips and candidates ----------

def slips(ledger):
    """Posts that are not quantity times the logged value: {item id: recomputed post}. Needs no check."""
    out = {}
    for i in ledger.items:
        want = money(i.qty, ledger.lookups[i.source].value)
        if abs(i.posted - want) > POST_TOL:
            out[i.id] = want
    return out


@dataclass(frozen=True)
class Candidate:
    source: int
    key: str
    used: float
    implied: float      # the one value that would close the gap
    low: float          # range of values that close it within rounding
    high: float
    items: tuple

    @property
    def change(self):
        return self.implied / self.used - 1 if self.used > 0 else inf


def candidates(ledger, check, bound=None):
    """Single tool results that could explain the whole open gap if they alone were wrong.
    bound: largest accepted |implied / used - 1|; None keeps every positive implied value."""
    if check.subtotals:
        keys = check.open_keys(ledger)
        if len(keys) > 1:
            return []           # more than one source is needed
        if keys:
            gap = check.gap(ledger, keys[0])
        else:                   # only a key without a subtotal can explain an open total
            keys, gap = [k for k in ledger.keys() if k not in check.subtotals], check.gap(ledger)
            if not keys or not check.total_open(ledger):
                return []
    else:
        if not check.total_open(ledger):
            return []
        keys, gap = ledger.keys(), check.gap(ledger)
    out = []
    n = sum(i.key in keys for i in ledger.items)
    for s in sorted({i.source for i in ledger.items if i.key in keys}):
        its = [i for i in ledger.items if i.source == s]
        qty, used = sum(i.qty for i in its), ledger.lookups[s].value
        if qty == 0:
            continue            # no value of this result can move the total
        implied, room = used + gap / qty, tolerance(n) / abs(qty)
        c = Candidate(s, its[0].key, used, implied, implied - room, implied + room, tuple(i.id for i in its))
        if implied > 0 and (bound is None or abs(c.change) <= bound + 1e-12):
            out.append(c)
    return out


# ---------- 2. re-query plan and verdict policy ----------

def _h(p):
    return 0.0 if p <= 0 or p >= 1 else -p * log2(p) - (1 - p) * log2(1 - p)


@dataclass(frozen=True)
class Plan:
    order: tuple        # keys, most informative first
    bits: dict          # expected information of asking each key first
    expected: float     # expected number of re-queries if exactly one candidate is wrong
    worst: int


def plan_requeries(cands, prior=None, persist=0.0, exposure=None):
    """Order the keys by expected information about which candidate is wrong.
    A re-query of key k answers 'changed' only if k is the wrong one and the fault does not repeat (1 - persist).
    prior: {key: weight}, uniform if absent. Ties are broken by exposure (USD posted), then by name."""
    keys = list(dict.fromkeys(c.key for c in cands))
    if not keys:
        return Plan((), {}, 0.0, 0)
    w = {k: float((prior or {}).get(k, 0 if prior else 1)) for k in keys}
    z = sum(w.values())
    p = {k: (w[k] / z if z else 1 / len(keys)) for k in keys}
    bits = {k: _h(p[k] * (1 - persist)) - p[k] * _h(persist) for k in keys}
    # equal information at p and 1 - p: ask the likelier key first
    order = tuple(sorted(keys, key=lambda k: (-round(bits[k], 12), -p[k], -(exposure or {}).get(k, 0), k)))
    exp = sum((n + 1) * p[k] * (1 - persist) for n, k in enumerate(order)) + len(keys) * persist
    return Plan(order, bits, exp, len(keys))


def _exposure(ledger):
    return {k: ledger.total(k) for k in ledger.keys()}


@dataclass(frozen=True)
class Verdict:
    action: str         # OK, BLOCK, WITHHOLD, CONTRADICTED, ALLOW, UNSUPPORTED
    reason: str
    candidates: tuple = ()
    slips: tuple = ()
    plan: Plan = None


def review_verdict(ledger, check, anything_wrong, named=None, bound=None):
    """Police a model's verdict. named: item ids it calls wrong; None or empty means 'unknown which'."""
    sl = slips(ledger)
    fixed = ledger.with_posts(sl)
    still = check.is_open(fixed)
    cands = candidates(fixed, check, bound)
    plan = plan_requeries(cands, exposure=_exposure(ledger))
    v = lambda a, r: Verdict(a, r, tuple(cands), tuple(sl), plan)
    if not check.is_open(ledger) and not sl:
        return v("UNSUPPORTED", "the check matches and the arithmetic is right") if anything_wrong else v("OK", "nothing open")
    if not anything_wrong:
        return v("BLOCK", "the check is still open" if check.is_open(ledger) else "a post differs from quantity times value")
    if not named:
        return v("OK", "stated as unknown")
    if still and not cands:
        return v("WITHHOLD", "no single tool result explains the gap")
    if len(cands) > 1:
        return v("WITHHOLD", f"{len(cands)} tool results fit the gap")
    want = set(sl) | (set(cands[0].items) if cands else set())
    return v("ALLOW", "the only explanation that fits") if set(named) == want else v("CONTRADICTED", "the named items are not the ones that fit")


# ---------- 3. acceptance of a proposed repair ----------

@dataclass(frozen=True)
class Decision:
    status: str         # ACCEPT, REJECT, NEEDS_EVIDENCE, NOTHING
    reasons: tuple = ()
    ask: tuple = ()     # keys to look up again
    fitted: tuple = ()  # keys whose new value is the one implied by the gap: the matching check is no evidence for them


def accept_repair(ledger, check, proposal, evidence=(), accept_subtotal_fit=False):
    """proposal: {item id: new post}. evidence: Lookup results obtained after the post, from a tool."""
    ids = {i.id for i in ledger.items}
    unknown = [k for k in proposal if k not in ids]
    if unknown:
        return Decision("REJECT", ("unknown item",))
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not isfinite(v) for v in proposal.values()):
        return Decision("REJECT", ("a proposed post is not a number",))
    change = {i.id: proposal[i.id] for i in ledger.items if i.id in proposal and abs(proposal[i.id] - i.posted) > 0.005}
    if not change:
        return Decision("NOTHING")
    after = ledger.with_posts(change)
    bad, ask, fitted, arithmetic = [], [], [], slips(ledger)
    recomputed = ledger.with_posts(arithmetic)
    parts = [(recomputed, check)]
    if len(check.open_keys(recomputed)) > 1:    # one subtotal per key: each open key has its own implied value
        parts = [(replace(recomputed, items=tuple(i for i in recomputed.items if i.key == k)), Check(check.subtotals[k])) for k in check.open_keys(recomputed)]
    cands = {c.source: c for part in parts for c in candidates(*part)}
    for s in sorted({i.source for i in ledger.items if i.id in change}):
        its = [i for i in after.items if i.source == s]
        used, key = ledger.lookups[s].value, its[0].key
        if all(abs(i.posted - money(i.qty, used)) <= POST_TOL for i in its if i.id in change):
            continue            # restores quantity times the logged value: the log itself is the evidence
        lo = max((i.posted / i.qty - POST_TOL / abs(i.qty) for i in its if i.qty), default=0)
        hi = min((i.posted / i.qty + POST_TOL / abs(i.qty) for i in its if i.qty), default=inf)
        if lo > hi:
            bad.append(f"{key}: items that share one tool result are not corrected by one value")
            continue
        c = cands.get(s)
        if c and lo <= c.high and hi >= c.low:
            fitted.append(key)
        seen = [v for v in [e.value for e in evidence if e.key == key] + [l.value for n, l in enumerate(ledger.lookups) if l.key == key and n != s] if usable(v)]
        if any(all(abs(i.posted - money(i.qty, v)) <= POST_TOL for i in its) for v in seen):
            continue
        if seen:
            bad.append(f"{key}: a second lookup does not give these posts")
        else:
            ask.append(key)
    if check.is_open(after):
        bad.append("a known total is still open: " + (", ".join(check.open_keys(after)) or "total"))
    if bad:
        return Decision("REJECT", tuple(bad), tuple(ask), tuple(fitted))
    if ask and not (accept_subtotal_fit and check.subtotals and all(k in check.subtotals for k in ask)):
        return Decision("NEEDS_EVIDENCE", ("the check was used to find the value" if fitted else "no independent source",), tuple(ask), tuple(fitted))
    return Decision("ACCEPT", (), (), tuple(fitted))


def gate(ledger, check, proposal, query, **kw):
    """accept_repair with permission to ask the tool. Returns (decision, evidence used)."""
    d, ev = accept_repair(ledger, check, proposal, **kw), []
    if d.status == "NEEDS_EVIDENCE":
        ev = [Lookup(k, v) for k in d.ask for v in [query(k)] if usable(v)]
        d = accept_repair(ledger, check, proposal, ev, **kw)
    return d, ev


# ---------- 4. the loop ----------

@dataclass
class Result:
    status: str                     # CLEAN, REPAIRED, PARTIAL (something written, something handed over), HANDOVER
    ledger: Ledger
    lookups: int = 0
    changed: dict = field(default_factory=dict)     # item id -> new post
    suspects: list = field(default_factory=list)    # keys that a person should look at
    conflicts: list = field(default_factory=list)   # keys for which the tool gave more than one value
    slips: list = field(default_factory=list)
    reason: str = ""


def _solutions(ledger, keys, target, observed, max_changed, check=None):
    """Smallest sets of keys that, moved to a value a tool really returned, make the posts of `keys` add up to target.
    One value per key: the task says that values do not change during the run.
    check: if given, a solution must also leave every subtotal it knows closed."""
    its = {k: [i for i in ledger.items if i.key == k] for k in keys}
    tol = tolerance(sum(map(len, its.values())))
    base = {k: sum(i.posted for i in its[k]) for k in keys}
    opt = {}
    for k in keys:
        opt[k] = {}
        for v in dict.fromkeys(observed.get(k, ())):
            p = {i.id: money(i.qty, v) for i in its[k]}
            if any(abs(p[i.id] - i.posted) > 0.005 for i in its[k]):
                opt[k][v] = (sum(p.values()) - base[k], p)
    gap = target - sum(base.values())
    for size in range(min(max_changed, len(keys)) + 1):
        sols = []
        for ks in combinations([k for k in keys if opt[k]], size):
            for vs in product(*(opt[k] for k in ks)):
                if abs(gap - sum(opt[k][v][0] for k, v in zip(ks, vs))) <= tol:
                    new = {a: b for k, v in zip(ks, vs) for a, b in opt[k][v][1].items()}
                    if new not in sols and not (check and check.open_keys(ledger.with_posts(new))):
                        sols.append(new)        # two values that round to the same posts are one solution
        if sols:
            return sols
    return []


def run_loop(ledger, check, query, fallback=None, order=None, max_lookups=None, max_changed=3, accept_subtotal_fit=False):
    """detect, enumerate, re-query, repair, verify. query(key) and fallback(key) return a value or None.
    fallback should be a different source; it is asked only when the first tool did not settle a block.
    order: keys to ask first, overriding the plan."""
    fix = slips(ledger)
    fixed = ledger.with_posts(fix)
    observed = {k: [l.value for l in ledger.lookups if l.key == k and usable(l.value)] for k in ledger.keys()}
    res = Result("CLEAN", ledger, slips=sorted(fix))
    subs = check.subtotals or {}
    # a block is a set of keys with its own target; nothing is written in a block that does not close
    if subs and all(k in subs for k in ledger.keys()):
        blocks = [([k], subs[k]) for k in ledger.keys()]
    else:
        blocks = [(ledger.keys(), check.total + check.stated)]
    partial = check if subs and len(blocks) == 1 and len(ledger.keys()) > 1 else None   # subtotals for some keys only
    unsolved, stuck = [], False

    def attempt(keys, target):
        sols = _solutions(fixed, keys, target, observed, max_changed, partial)
        fixes = {i.id: fix[i.id] for i in fixed.items if i.key in keys and i.id in fix}
        if not sols and fixes:      # the odd post may be right and the logged value wrong
            return _solutions(ledger, keys, target, observed, max_changed, partial)
        return [{**fixes, **s} for s in sols]

    def ask(fn, key):
        if max_lookups is not None and res.lookups >= max_lookups:
            return
        res.lookups += 1
        v = fn(key)
        if usable(v):
            observed[key].append(v)

    for keys, target in blocks:
        sols = attempt(keys, target)
        rounds = []
        if len(sols) != 1:
            if subs and len(keys) == 1:
                first = list(keys)
            else:
                cands = candidates(fixed, Check(target), None)
                first = list(plan_requeries(cands, exposure=_exposure(fixed)).order)
                first += sorted((k for k in keys if k not in first), key=lambda k: -fixed.total(k))
            if order:
                first = [k for k in order if k in keys] + [k for k in first if k not in order]
            rounds = [(query, lambda: first), (query, lambda: [k for k in first if len(set(observed[k])) > 1])]
            if fallback:
                rounds.append((fallback, lambda: first))
        for fn, which in rounds:
            for k in which():
                if len(sols) == 1:
                    break
                ask(fn, k)
                sols = attempt(keys, target)
        if len(sols) != 1 and accept_subtotal_fit and subs and len(keys) == 1:
            its = [i for i in fixed.items if i.key == keys[0]]
            qty = sum(i.qty for i in its)
            v = target / qty if qty else 0
            p = {i.id: money(i.qty, v) for i in its}
            if v > 0 and abs(sum(p.values()) - target) <= tolerance(len(its)):
                sols = [p]
        if len(sols) == 1:
            old = ledger.posts()
            res.changed.update({a: b for a, b in sols[0].items() if abs(b - old[a]) > 0.005})
        else:
            unsolved, stuck = unsolved + keys, True
    res.ledger = ledger.with_posts(res.changed)
    res.conflicts = [k for k in ledger.keys() if len(set(observed[k])) > 1]
    outside = not stuck and check.total_open(res.ledger)
    if stuck or outside:
        res.suspects = unsolved
        res.status = "PARTIAL" if res.changed else "HANDOVER"
        if outside:
            res.reason = "every subtotal matches, so the rest of the gap is outside the ledger"
        elif any(k in res.conflicts for k in unsolved):
            res.reason = "the tool contradicts itself and no combination of its values closes the check"
        else:
            res.reason = "the tool repeats its values: it is wrong in a stable way, or the gap is not a lookup error"
    elif res.changed:
        res.status = "REPAIRED"
    return res
