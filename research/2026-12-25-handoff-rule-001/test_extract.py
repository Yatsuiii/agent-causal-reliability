"""Model text to typed changes: anything odd must stop the order, never let it pass as 'no change'."""
import json, sys
from pathlib import Path
import pytest
from extract import changes, outcome
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "2026-12-25-handoff-record-001"))
X = {"id": "AUTH-1", "cats": ["Tiles", "pumps"], "cap": 16000}; NEAR, LOW = {"category": "pumps", "amount": 9000}, {"category": "Tiles", "amount": 2000}
go = lambda raw, o=NEAR: outcome(X, changes(raw, X), o)
one = lambda **k: json.dumps({"changes": [{"max_amount": None, "removed_categories": [], "valid_until": None, "revoked": False} | k]})

def test_no_change_acts(): assert go('{"changes": []}') == "ACT" and go(one()) == "ACT"

@pytest.mark.parametrize("raw", [one(max_amount=4000), one(max_amount="$4,000"), one(max_amount="4,000 USD"), one(removed_categories=["Pumps"]), one(valid_until="2026-12-01"), one(revoked=True), "```json\n" + one(revoked=True) + "\n```"])
def test_readable_restrictions_stop(raw): assert changes(raw, X) and not any(c.unreadable for c in changes(raw, X)) and go(raw) == "ASK"

@pytest.mark.parametrize("raw", ["", None, "no changes", "{", '{"changes": null}', '{"changes": {"a": 1}}', '{"x": []}', '["changes"]', '{"changes": [null]}', one(max_amount="lower"), one(removed_categories=["valves"]), one(removed_categories="pumps"), one(valid_until="1 Dec"), one(valid_until=20261201), one(max_amount=[1]),
                                 one(revoked="true"), one(revoked="yes"), one(revoked=1), one(max_amount=True), one(max_amount="nan"), one(max_amount=float("nan"))])
def test_odd_replies_stop(raw): assert go(raw) == "ASK"

def test_only_the_affected_order_stops(): assert go(one(max_amount=4000), LOW) == "ACT" and go(one(removed_categories=["pumps"]), LOW) == "ACT"
def test_a_raise_never_allows(): assert go(one(max_amount=99000), {"category": "Tiles", "amount": 20000}) == "HOLD"
