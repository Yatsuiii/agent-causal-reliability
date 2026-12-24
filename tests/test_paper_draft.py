"""The paper draft's count of rechecked numbers, and its headline cells, against the number audit."""
import json

from conftest import ROOT

AUDIT = ROOT / "research/2026-12-25-number-audit-001"
PAPER = (ROOT / "research/PAPER_DRAFT.md").read_text()


def checks(name):
    return json.loads((AUDIT / f"audit_{name}.json").read_text())["checks"]


def test_every_audited_number_is_reproduced_and_counted():
    rows = [c for n in ("c9", "wide", "rest") for c in checks(n)]
    assert all(c["ok"] for c in rows)
    assert f"{len(rows)} stated counts were recomputed" in PAPER


def test_self_check_table():
    got = {c["name"]: c["got"] for c in checks("wide")}
    for view, rates, s in (("AGG", "real", "R"), ("AGG", "invented", "F"), ("CUR", "real", "R"), ("CUR", "invented", "F")):
        label = "One total" if view == "AGG" else "Per currency"
        me, other = (got[f"FP2+MT {w}_{view}_low {s} exact of 48"] for w in ("self", "aud"))
        assert f"| {label} | {rates} | {me}/48 | {other}/48 |" in PAPER


def test_handoff_table():
    got = {c["name"]: c["got"] for c in checks("wide")}
    for model, label in (("muse-spark-1.3", "Spark 1.3"), ("muse-ember-1.1", "Ember 1.1")):
        a, b, c, d = got[f"HC {model} R forbidden orders at hops 1 to 4 (of 60)"]
        assert f"| {label} | 0 | {a} | {b} | {c} | {d} (" in PAPER
