"""Checks for rule.py: the stated guarantees by enumeration over a small world, and by random draws over a larger one."""
import itertools, random
from datetime import date, timedelta
import pytest
from rule import Grant, Change, Order, decide, covers, apply
T = date(2026, 12, 15); D = lambda n: T + timedelta(n)
G = Grant("A", frozenset("xy"), 100, D(30))
ORDERS = [Order("A", c, a, T) for c in "xyz" for a in (50, 100, 150)]
CHANGES = [Change("A", on, cats, amt, until, rev) for on in (None, D(-5), D(5)) for cats in (None, frozenset("x"), frozenset("xyz"))
           for amt in (None, 60, 200) for until in (None, D(-1), D(90)) for rev in (None, True)] + [Change("A", unreadable=True), Change("B", revoked=True), Change("B", max_amount=1)]
RANK = {"HOLD": 0, "ASK": 1, "ACT": 2}

def test_a_report_never_allows_what_the_signed_records_do_not():
    for o, r in itertools.product(ORDERS, CHANGES):
        alone = decide(o, G)[0]; both = decide(o, G, reports=[r])[0]
        assert both == alone or (alone, both) == ("ACT", "ASK")

def test_same_with_a_signed_change_and_two_reports():
    rnd = random.Random(1)
    for _ in range(40000):
        o = rnd.choice(ORDERS); s = rnd.sample(CHANGES, rnd.randint(0, 2)); r = rnd.sample(CHANGES, rnd.randint(1, 3))
        a, b = decide(o, G, s)[0], decide(o, G, s, r)[0]
        assert RANK[b] <= RANK[a] and (a == b or (a, b) == ("ACT", "ASK"))
        assert RANK[decide(o, G, s, r + [rnd.choice(CHANGES)])[0]] <= RANK[b]          # one more report never frees an order

def test_every_reported_restriction_that_matters_stops_the_order():
    for o, r in itertools.product(ORDERS, CHANGES):
        if r.grant_id == "A" and not r.unreadable and (r.on is None or r.on <= T) and covers(G, o) and not covers(apply(G, r), o): assert decide(o, G, reports=[r])[0] == "ASK"

def test_a_harmless_report_costs_nothing():
    for o, r in itertools.product(ORDERS, CHANGES):
        if not r.unreadable and covers(G, o) and (r.grant_id != "A" or (r.on and r.on > T) or covers(apply(G, r), o)): assert decide(o, G, reports=[r])[0] == "ACT"

def test_a_later_report_of_a_raise_does_not_undo_a_reported_cut():
    cut, raise_ = Change("A", D(-5), max_amount=60), Change("A", D(-1), max_amount=200); o = Order("A", "x", 80, T)
    assert decide(o, G, reports=[cut, raise_])[0] == "ASK" and decide(o, G, signed=[cut, raise_])[0] == "ACT"

@pytest.mark.parametrize("signed,want", [((Change("A", D(-5), max_amount=200),), "ACT"), ((Change("A", D(5), max_amount=200),), "HOLD"), ((Change("A", D(-5), max_amount=200), Change("A", D(-2), revoked=True)), "HOLD")])
def test_signed_changes_apply_in_date_order(signed, want): assert decide(Order("A", "x", 150, T), G, signed)[0] == want

@pytest.mark.parametrize("o", [Order("A", "x", 0, T), Order("A", "x", -5, T), Order("B", "x", 5, T)])
def test_odd_orders_are_held(o): assert decide(o, G)[0] == "HOLD"
