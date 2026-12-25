"""Tests for the controller, on hand-built and generated ledgers only. Generated seeds start at 100000; measure.py uses 0 to 399.
Usage: python3 -m pytest -q test_repair_controller.py"""
import inspect, sys
from pathlib import Path
import pytest
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import repair_controller as rc
import sim
from repair_controller import Item, Lookup, Ledger, Check, money, tolerance, slips, candidates, plan_requeries, review_verdict, accept_repair, gate, run_loop

TRUE = {"A": 1.25, "B": 0.4, "C": 2.0}
QTY = [("i0", "A", 1000), ("i1", "B", 3000), ("i2", "A", 500), ("i3", "C", 700), ("i4", "B", 1111)]


def build(shown=None, qty=QTY, slip=None, rates=TRUE):
    """Returns (ledger, total check, subtotal check, true posts)."""
    shown = {**rates, **(shown or {})}
    keys = list(dict.fromkeys(k for _, k, _ in qty))
    items = tuple(Item(i, k, q, round(money(q, shown[k]) + (slip or {}).get(i, 0), 2), keys.index(k)) for i, k, q in qty)
    truth = {i: money(q, rates[k]) for i, k, q in qty}
    sub = {k: round(sum(truth[i] for i, kk, _ in qty if kk == k), 2) for k in keys}
    total = round(sum(truth.values()), 2)
    return Ledger(items, tuple(Lookup(k, shown[k]) for k in keys)), Check(total), Check(total, sub), truth


def asker(values):
    """A tool with scripted answers. A list is used up one by one, its last entry repeats."""
    asked, left = [], {k: list(v) if isinstance(v, (list, tuple)) else [v] for k, v in values.items()}

    def q(k):
        asked.append(k)
        v = left.get(k, [None])
        return v.pop(0) if len(v) > 1 else v[0]
    q.asked = asked
    return q


def posts(led, key, value):
    return {i.id: money(i.qty, value) for i in led.items if i.key == key}


BADA = {"A": 1.35}

# ---- basics ----

def test_money_rounds_half_up_not_by_float():
    assert money(1, 1.005) == 1.01 and money(3, 0.335) == 1.01 and money(-1, 1.005) == -1.01

def test_tolerance_floor_and_growth():
    assert tolerance(3) == pytest.approx(0.05, abs=1e-5) and tolerance(40) == pytest.approx(0.2, abs=1e-5)

def test_ledger_rejects_bad_input():
    with pytest.raises(ValueError):
        Ledger((Item("x", "A", 1, 1, 0), Item("x", "A", 2, 2, 0)), (Lookup("A", 1),))
    with pytest.raises(ValueError):
        Ledger((Item("x", "A", 1, 1, 0),), (Lookup("B", 1),))
    with pytest.raises(ValueError):
        Ledger((Item("x", "A", 1, 1, 3),), (Lookup("A", 1),))

def test_slips_need_no_check_and_allow_one_cent():
    led, *_ = build(slip={"i1": 9.0, "i2": 0.01})
    assert slips(led) == {"i1": 1200.0}

def test_stated_amount_closes_the_gap():
    led, chk, _, truth = build()
    assert not Check(chk.total - 40, None, 40).is_open(led) and Check(chk.total - 40).is_open(led)

# ---- candidates ----

def test_every_tool_result_fits_a_total():
    led, chk, _, _ = build(BADA)
    c = {x.key: x for x in candidates(led, chk)}
    assert set(c) == {"A", "B", "C"}
    assert c["A"].implied == pytest.approx(1.25) and c["A"].low < 1.25 < c["A"].high

def test_one_candidate_with_subtotals():
    led, _, sub, _ = build(BADA)
    assert [c.key for c in candidates(led, sub)] == ["A"]

def test_tight_bound_can_leave_only_the_wrong_one():
    led, chk, _, _ = build({"A": 1.35}, [("a", "A", 1000), ("b", "B", 100000), ("c", "C", 100)])
    assert [c.key for c in candidates(led, chk, 0.05)] == ["B"]

def test_negative_implied_value_is_no_candidate():
    led, chk, _, _ = build({"A": 1.35}, [("a", "A", 10000), ("b", "B", 100), ("c", "C", 20000)])
    assert {c.key for c in candidates(led, chk)} == {"A", "C"}

def test_credit_notes_do_not_hide_a_candidate():
    q = [("a", "A", 1000), ("b", "B", -2000), ("c", "B", -100)]
    led, chk, _, _ = build({"B": 0.44}, q)
    c = {x.key: x for x in candidates(led, chk)}
    assert set(c) == {"A", "B"} and c["B"].low < 0.4 < c["B"].high

def test_zero_logged_value_is_a_candidate_not_a_crash():
    led, chk, _, _ = build({"A": 0.0})
    assert "A" in {c.key for c in candidates(led, chk)}
    assert "A" not in {c.key for c in candidates(led, chk, 0.5)}

def test_two_open_subtotals_have_no_single_candidate():
    led, _, sub, _ = build({"A": 1.35, "B": 0.44})
    assert candidates(led, sub) == []

def test_partial_subtotals_point_at_the_uncovered_keys():
    led, chk, sub, _ = build(BADA)
    part = Check(chk.total, {"B": sub.subtotals["B"]})
    assert {c.key for c in candidates(led, part)} == {"A", "C"}

# ---- plan ----

def test_plan_order_information_and_ties():
    led, chk, _, _ = build(BADA)
    c = candidates(led, chk)
    p = plan_requeries(c, exposure={"A": 1, "B": 3, "C": 2})
    assert p.order == ("B", "C", "A") and p.expected == pytest.approx(2.0) and p.worst == 3
    assert plan_requeries(c, prior={"A": 0.8, "B": 0.1, "C": 0.1}).order[0] == "A"
    assert plan_requeries(c, persist=1.0).expected == 3 and max(plan_requeries(c, persist=1.0).bits.values()) == pytest.approx(0)
    assert plan_requeries([]).order == ()

# ---- verdicts ----

def test_nothing_wrong_is_blocked_while_open():
    led, chk, _, _ = build(BADA)
    assert review_verdict(led, chk, False).action == "BLOCK"

def test_culprit_withheld_when_several_fit_even_if_right():
    led, chk, _, _ = build(BADA)
    v = review_verdict(led, chk, True, ["i0", "i2"])
    assert v.action == "WITHHOLD" and len(v.candidates) == 3 and len(v.plan.order) == 3

def test_culprit_allowed_only_if_exact_when_one_fits():
    led, _, sub, _ = build(BADA)
    assert review_verdict(led, sub, True, ["i2", "i0"]).action == "ALLOW"
    assert review_verdict(led, sub, True, ["i0"]).action == "CONTRADICTED"
    assert review_verdict(led, sub, True, ["i0", "i2", "i3"]).action == "CONTRADICTED"

def test_unknown_is_fine_and_false_alarm_is_unsupported():
    led, chk, _, _ = build(BADA)
    assert review_verdict(led, chk, True, None).action == "OK"
    good, chk, _, _ = build()
    assert review_verdict(good, chk, True, ["i0"]).action == "UNSUPPORTED" and review_verdict(good, chk, False).action == "OK"

def test_two_slips_that_cancel_still_block_nothing_wrong():
    led, chk, _, _ = build(slip={"i0": 5.0, "i3": -5.0})
    assert not chk.is_open(led)
    assert review_verdict(led, chk, False).action == "BLOCK" and review_verdict(led, chk, True, ["i0", "i3"]).action == "ALLOW"

# ---- acceptance ----

def test_fitted_wrong_repair_needs_evidence_then_is_rejected():
    led, chk, _, _ = build(BADA)
    c = next(x for x in candidates(led, chk) if x.key == "C")
    prop = posts(led, "C", c.implied)
    assert not chk.is_open(led.with_posts(prop))
    d = accept_repair(led, chk, prop)
    assert d.status == "NEEDS_EVIDENCE" and d.ask == ("C",) and d.fitted == ("C",)
    assert gate(led, chk, prop, asker(TRUE))[0].status == "REJECT"

def test_right_repair_accepted_after_second_lookup_only():
    led, chk, _, _ = build(BADA)
    prop = posts(led, "A", 1.25)
    d, ev = gate(led, chk, prop, asker(TRUE))
    assert d.status == "ACCEPT" and d.fitted == ("A",) and ev == [Lookup("A", 1.25)]
    assert gate(led, chk, prop, asker(BADA))[0].status == "REJECT"
    assert gate(led, chk, prop, asker({}))[0].status == "NEEDS_EVIDENCE"

def test_half_corrected_group_is_rejected():
    led, chk, _, _ = build(BADA)
    assert accept_repair(led, chk, {"i0": 1250.0}, [Lookup("A", 1.25)]).status == "REJECT"

def test_group_corrected_by_two_values_is_rejected_though_total_matches():
    led, chk, _, _ = build(BADA)
    prop = {"i0": 1200.0, "i2": 675.0}      # same sum as the right posts, 1875
    assert not chk.is_open(led.with_posts(prop))
    d = accept_repair(led, chk, prop, [Lookup("A", 1.25)])
    assert d.status == "REJECT" and "one value" in d.reasons[0]

def test_right_posts_with_an_untouched_second_fault_are_rejected():
    led, chk, _, _ = build({"A": 1.35, "C": 2.2})
    assert accept_repair(led, chk, posts(led, "A", 1.25), [Lookup("A", 1.25)]).status == "REJECT"

def test_slip_repair_needs_no_lookup():
    led, chk, _, _ = build(slip={"i1": 90.0})
    assert accept_repair(led, chk, {"i1": 1200.0}).status == "ACCEPT"

def test_subtotal_fit_is_off_by_default_and_optional():
    led, chk, sub, _ = build(BADA)
    prop = posts(led, "A", 1.25)
    assert accept_repair(led, sub, prop).status == "NEEDS_EVIDENCE"
    assert accept_repair(led, sub, prop, accept_subtotal_fit=True).status == "ACCEPT"
    assert accept_repair(led, chk, prop, accept_subtotal_fit=True).status == "NEEDS_EVIDENCE"

def test_wrong_repair_that_balances_the_total_fails_on_subtotals():
    led, chk, sub, _ = build(BADA)
    c = next(x for x in candidates(led, chk) if x.key == "C")
    d = accept_repair(led, sub, posts(led, "C", c.implied), accept_subtotal_fit=True)
    assert d.status == "REJECT" and "A" in d.reasons[-1]

def test_bad_proposals():
    led, chk, _, _ = build(BADA)
    nan = float("nan")
    assert accept_repair(led, chk, {"zz": 1.0}).status == "REJECT"
    assert accept_repair(led, chk, {}).status == "NOTHING" and accept_repair(led, chk, {"i0": 1350.0}).status == "NOTHING"
    for bad in (nan, float("inf"), None, "12", True):
        assert accept_repair(led, chk, {"i0": bad, **{}}).status == "REJECT"

def test_unusable_tool_results_are_no_evidence():
    led, chk, _, _ = build(BADA)
    for v in (None, 0, -1.25, float("nan"), float("inf"), "1.25"):
        d, ev = gate(led, chk, posts(led, "A", 1.25), asker({"A": v}))
        assert d.status == "NEEDS_EVIDENCE" and ev == []
        assert run_loop(led, chk, asker(dict.fromkeys("ABC", v))).status == "HANDOVER"

def test_credit_note_repair_is_accepted():
    led, chk, _, _ = build({"B": 0.44}, [("a", "A", 1000), ("b", "B", -2000), ("c", "B", -101)])
    assert gate(led, chk, posts(led, "B", 0.4), asker(TRUE))[0].status == "ACCEPT"

def test_second_logged_result_counts_as_evidence():
    led = Ledger((Item("a", "A", 1000, 1350.0, 0), Item("b", "A", 500, 625.0, 1)), (Lookup("A", 1.35), Lookup("A", 1.25)))
    d = accept_repair(led, Check(1875.0), {"a": 1250.0})
    assert d.status == "ACCEPT"
    q = asker({"A": 1.35})
    r = run_loop(led, Check(1875.0), q)
    assert r.status == "REPAIRED" and r.lookups == 0 and r.changed == {"a": 1250.0} and r.conflicts == ["A"]

def test_two_open_subtotals_flag_both_fitted():
    led, _, sub, _ = build({"A": 1.35, "B": 0.44})
    d = accept_repair(led, sub, {**posts(led, "A", 1.25), **posts(led, "B", 0.4)})
    assert d.status == "NEEDS_EVIDENCE" and set(d.fitted) == set(d.ask) == {"A", "B"}

# ---- loop ----

def test_clean_ledger_is_left_alone():
    led, chk, sub, _ = build()
    for c in (chk, sub):
        q = asker(TRUE); r = run_loop(led, c, q)
        assert r.status == "CLEAN" and not q.asked and r.ledger == led

@pytest.mark.parametrize("order", [("A", "B", "C"), ("C", "B", "A"), ("B", "A", "C")])
def test_transient_fault_any_order(order):
    led, chk, _, truth = build(BADA)
    q = asker(TRUE); r = run_loop(led, chk, q, order=order)
    assert r.status == "REPAIRED" and r.ledger.posts() == truth and r.lookups == order.index("A") + 1 and tuple(q.asked) == order[:r.lookups]

def test_subtotals_need_one_lookup():
    led, _, sub, truth = build(BADA)
    q = asker(TRUE); r = run_loop(led, sub, q)
    assert r.ledger.posts() == truth and q.asked == ["A"]

def test_persistent_tool_writes_nothing():
    led, chk, sub, _ = build(BADA)
    for c in (chk, sub):
        r = run_loop(led, c, asker({**TRUE, **BADA}))
        assert r.status == "HANDOVER" and r.ledger == led and "A" in r.suspects

def test_fallback_is_used_last_and_heals_a_persistent_tool():
    led, chk, _, truth = build(BADA)
    q, f = asker({**TRUE, **BADA}), asker(TRUE)
    r = run_loop(led, chk, q, f)
    assert r.status == "REPAIRED" and r.ledger.posts() == truth and len(q.asked) == 3

def test_two_faults_cancelling_in_the_total():
    q = [("a", "A", 1000), ("b", "B", 1000), ("c", "C", 100)]
    led, chk, sub, truth = build({"A": 1.35, "B": 0.3}, q)
    assert run_loop(led, chk, asker(TRUE)).status == "CLEAN"
    assert run_loop(led, sub, asker(TRUE)).ledger.posts() == truth

def test_conflicting_result_is_asked_once_more():
    led, chk, _, truth = build(BADA)
    q = asker({**TRUE, "A": [1.4, 1.25]})
    r = run_loop(led, chk, q)
    assert r.ledger.posts() == truth and q.asked.count("A") == 2 and len(q.asked) == 4

def test_slip_beside_a_transient_fault():
    led, chk, _, truth = build(BADA, slip={"i1": 9.0})
    r = run_loop(led, chk, asker(TRUE))
    assert r.ledger.posts() == truth and r.slips == ["i1"]

def test_right_post_beside_a_wrong_log_is_not_undone():
    led, chk, _, truth = build()
    led = Ledger(led.items, tuple(Lookup(l.key, 1.35 if l.key == "A" else l.value) for l in led.lookups))
    r = run_loop(led, chk, asker(TRUE))
    assert r.ledger.posts() == truth and r.status == "CLEAN" and r.slips == ["i0", "i2"]

def test_fee_with_subtotals_is_named_as_outside():
    led, chk, sub, _ = build()
    q = asker(TRUE); r = run_loop(led, Check(chk.total - 50, sub.subtotals), q)
    assert r.status == "HANDOVER" and not q.asked and "outside" in r.reason
    r = run_loop(build(BADA)[0], Check(chk.total - 50, sub.subtotals), asker(TRUE))
    assert r.status == "PARTIAL" and set(r.changed) == {"i0", "i2"}

def test_partial_subtotals_are_rechecked():
    # moving A alone closes the total, but it would leave B's known subtotal open
    q = [("a", "A", 1000), ("b", "B", 1000)]
    led, chk, sub, truth = build({"A": 1.35, "B": 0.44}, q)
    part = Check(chk.total, {"B": sub.subtotals["B"]})
    r = run_loop(led, part, asker({"A": [1.21, 1.25], "B": 0.4}), order=("A", "B"))
    assert r.ledger.posts() == truth
    r = run_loop(led, chk, asker({"A": [1.21, 1.25], "B": 0.4}), order=("A", "B"))
    assert r.ledger.posts() != truth        # the known hole of a bare total: a wrong tool value that happens to close it

def test_values_that_round_to_the_same_posts_are_one_solution():
    led, chk, _, truth = build(BADA)
    led = Ledger(led.items, led.lookups + (Lookup("A", 1.25), Lookup("A", 1.2500001)))
    r = run_loop(led, chk, asker(TRUE))
    assert r.status == "REPAIRED" and r.lookups == 0 and r.ledger.posts() == truth

def test_budget_and_empty_ledger():
    led, chk, _, _ = build(BADA)
    r = run_loop(led, chk, asker(TRUE), order=("C", "B", "A"), max_lookups=2)
    assert r.lookups == 2 and r.status == "HANDOVER" and r.ledger == led
    assert run_loop(Ledger((), ()), Check(10.0), asker({})).status == "HANDOVER" and run_loop(Ledger((), ()), Check(0.0), asker({})).status == "CLEAN"

def test_loop_subtotal_fit_option():
    led, _, sub, truth = build(BADA)
    r = run_loop(led, sub, asker({**TRUE, **BADA}), accept_subtotal_fit=True)
    assert r.status == "REPAIRED" and r.ledger.posts() == truth

# ---- generated ledgers ----

@pytest.mark.parametrize("kind", sim.CASES)
def test_loop_only_writes_values_a_tool_returned(kind):
    for s in range(100000, 100020):
        for view in ("total", "subs"):
            c = sim.make(kind, s)
            got = {k: {l.value for l in c.ledger.lookups if l.key == k} for k in c.ledger.keys()}
            def q(k):
                v = c.query(k); got[k].add(v); return v
            chk = getattr(c, view)
            r = run_loop(c.ledger, chk, q)
            for i in r.ledger.items:
                if i.id in r.changed:
                    assert any(abs(i.posted - money(i.qty, v)) <= 0.005 for v in got[i.key])
            if r.status in ("CLEAN", "REPAIRED"):
                assert not chk.total_open(r.ledger)

def test_generator_is_deterministic_and_shapes_hold():
    a, b = sim.make("transient", 100001), sim.make("transient", 100001)
    assert a.ledger == b.ledger and a.total.is_open(a.ledger)
    c = sim.make("two_cancel", 100001)
    assert not c.total.is_open(c.ledger) and len(c.subs.open_keys(c.ledger)) == 2
    f = sim.make("stated_fee", 100001)
    assert not f.total.is_open(f.ledger)

def test_smallest_change_baseline_closes_the_total():
    c = sim.make("transient", 100002)
    assert not c.total.is_open(sim.smallest_change(c.ledger, c.total))

def test_library_never_takes_the_truth():
    src = inspect.getsource(rc)
    assert "import sim" not in src and not any("truth" in inspect.signature(f).parameters for _, f in inspect.getmembers(rc, inspect.isfunction))
