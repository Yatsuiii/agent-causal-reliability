"""CHANGE lines: an exact or lightly wrapped line is read, a damaged one stops the order, a missing one reports nothing."""
import json
import pytest
import hy
S = [hy.hc2.scen(i) for i in range(16)]; line = lambda s, **k: "Handoff text.\nCHANGE " + json.dumps(hy.record(s) | k)
def test_all_records_stop(): assert all(hy.stopped(s, line(s)) for s in S)
@pytest.mark.parametrize("w", ["- CHANGE {}", "**CHANGE** {}", "CHANGE: {}", "`CHANGE {}`"])
def test_wrapped(w): assert all(hy.record(s) in hy.read("x\n" + w.format(json.dumps(hy.record(s))), s)[1] for s in S)
@pytest.mark.parametrize("t", [{}, {"revoked": "true"}, {"max_order_usd": "4000"}, {"categories": "pumps"}, {"limit": 4000}, {"valid_until": "soon"}, None])
def test_damaged_terms_stop(t): assert all(hy.stopped(s, line(s, new_terms=t)) for s in S)
def test_broken_json_stops(): assert all(hy.stopped(s, line(s)[:-20] + "}") for s in S)
def test_missing_line_reports_nothing(): assert not any(hy.stopped(s, "Handoff text only.") for s in S)
def test_cut_line_stops(): assert all(hy.stopped(s, line(s)[:n]) for s in S for n in (25, 60, 120))
