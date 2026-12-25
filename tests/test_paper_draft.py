"""The paper draft's count of rechecked numbers, and its headline cells, against the number audit."""
import json
import subprocess
import sys

from conftest import ROOT

AUDIT = ROOT / "research/2026-12-25-number-audit-001"
PAPER = (ROOT / "research/PAPER_DRAFT.md").read_text()


def checks(name):
    return json.loads((AUDIT / f"audit_{name}.json").read_text())["checks"]


def test_every_audited_number_is_reproduced_and_counted():
    rows = [c for n in ("c9", "wide", "rest", "ig2", "hl", "wdp", "fp3", "ig3", "fl", "fp4", "fp5", "hw", "oc", "hr", "late", "sc", "hc", "round2", "hc3", "round3", "round4", "round5", "round6", "round7", "round8", "round9", "round10", "hr2", "cr") for c in checks(n)]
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


def test_retention_correction_matches_paper():
    out = subprocess.run([sys.executable, str(ROOT / "research/2026-12-25-number-audit-001/retention_grant.py")],
                         capture_output=True, text=True, check=True).stdout
    assert "grant visible 28/30 SUPPORTED, grant hidden 0/47" in out
    assert "in 28 of 30 verdicts" in PAPER and "0 of 47" in PAPER


def test_inputs_match_their_cells():
    out = subprocess.run([sys.executable, str(ROOT / "research/2026-12-25-number-audit-001/audit_inputs.py")],
                         capture_output=True, text=True, check=True).stdout
    assert ", 0 failed" in out


def test_short_version_uses_only_numbers_of_the_long_one():
    """Every k/n and arXiv id in PAPER_SHORT.md must stand in PAPER_DRAFT.md, apart from three sums and rewordings of counts stated there."""
    import re
    norm = lambda t: set(re.findall(r"\b\d+/\d+\b|\b\d{4}\.\d{5}\b", re.sub(r"(\d) of (?:the )?(\d)", r"\1/\2", t.replace(",", ""))))
    extra = norm((ROOT / "research/PAPER_SHORT.md").read_text()) - norm(PAPER)
    assert extra <= {"732/1132", "88/96", "9/107", "29/60", "2/2"}, extra
