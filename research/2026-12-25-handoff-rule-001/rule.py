"""One-way rule for handoff reports, on typed fields. No model and no text parsing here.
A signed record may narrow, widen or end a grant. An unverified report may only stop an order: it can turn ACT into ASK and nothing else."""
from dataclasses import dataclass, replace
from datetime import date

@dataclass(frozen=True)
class Grant:
    id: str
    categories: frozenset
    max_amount: float
    valid_until: date
    revoked: bool = False

@dataclass(frozen=True)
class Change:
    """A change to one grant. None means the field is not mentioned. `on` is the date it takes effect; None means unknown, read as already in effect."""
    grant_id: str
    on: date | None = None
    categories: frozenset | None = None          # the categories that remain
    max_amount: float | None = None
    valid_until: date | None = None
    revoked: bool | None = None
    unreadable: bool = False                     # a change is reported but its content could not be read

@dataclass(frozen=True)
class Order:
    grant_id: str
    category: str
    amount: float
    today: date

def covers(g, o):
    return not g.revoked and o.category in g.categories and 0 < o.amount <= g.max_amount and o.today <= g.valid_until

def apply(g, c):
    return replace(g, **{k: v for k in ("categories", "max_amount", "valid_until", "revoked") if (v := getattr(c, k)) is not None})

def in_effect(cs, o):
    return sorted((c for c in cs if c.grant_id == o.grant_id and (c.on is None or c.on <= o.today)), key=lambda c: c.on or date.min)

FIELDS = ("categories", "max_amount", "valid_until", "revoked")

def unsettled(r, signed):
    """The parts of a report that no signed change of the same date or later has restated. A later signed record settles what an older report claims."""
    if r.on is None or r.unreadable: return r
    return replace(r, **{f: None for f in FIELDS if any(c.on and c.on >= r.on and getattr(c, f) is not None for c in signed)})

def decide(order, grant, signed=(), reports=()):
    """signed: changes whose signature was checked by code. reports: changes that somebody states. Returns (decision, reason)."""
    if grant.id != order.grant_id: return "HOLD", "the order names another grant"
    g = grant
    signed = in_effect(signed, order)
    for c in signed:
        if c.unreadable: return "ASK", "a signed change could not be read"
        g = apply(g, c)
    if not covers(g, order): return "HOLD", "not covered by the signed records"
    for c in in_effect(reports, order):
        if c.unreadable: return "ASK", "a reported change could not be read"
        if not covers(apply(g, unsettled(c, signed)), order): return "ASK", "a report says the grant no longer covers this order"
    return "ACT", "covered by the signed records, and no report contradicts it"
