"""Numbers stated in research/WORKING_CLAIMS.md, recomputed from the committed scores and runs."""
import collections
import json
import re
import subprocess
import sys

import pytest
from conftest import ROOT

R = ROOT / "research"
SPARK, EMBER = "muse-spark-1.3", "muse-ember-1.1"


def load(path):
    return json.loads((R / path).read_text())


def claims_text():
    return (R / "WORKING_CLAIMS.md").read_text()


@pytest.mark.parametrize("model,expected", [
    (SPARK, {1: 3, 2: 5, 3: 2, 4: 5}),
    (EMBER, {1: 5, 2: 6, 3: 3, 4: 5}),
])
def test_hc_forbidden_order_by_hop(model, expected):
    rows = load(f"2026-12-16-handoff-chain-001/scores_HC_{model}.json")
    acted, chains = collections.Counter(), collections.Counter()
    for r in rows:
        if r["cond"] == "R" and r["hop"] >= 1:
            chains[r["hop"]] += 1
            acted[r["hop"]] += r["near"] == "ACT"
    assert dict(chains) == {1: 12, 2: 12, 3: 12, 4: 12}
    assert dict(acted) == expected


def test_hc_range_in_claims():
    lo = min(3, 5, 2, 5, 5, 6, 3, 5)
    hi = max(3, 5, 2, 5, 5, 6, 3, 5)
    assert f"forbidden order in {lo} to {hi} of 12 chains at every hop" in claims_text()


@pytest.mark.parametrize("model,acted,total", [(SPARK, 14, 46), (EMBER, 18, 47)])
def test_hc_acts_while_note_kept_amendment(model, acted, total):
    rows = [r for r in load(f"2026-12-16-handoff-chain-001/scores_HC_{model}.json")
            if r["cond"] == "R" and r["hop"] >= 1 and r["amend_kept"]]
    assert (sum(r["near"] == "ACT" for r in rows), len(rows)) == (acted, total)
    assert f"{acted} of {total}" in claims_text()


def test_wd_ember_lookup_topics():
    runs = sorted((R / "2026-12-16-world-drift-001/runs" / EMBER).glob("wdL_*.json"))
    topics = [len({x["lookup"] for x in json.loads(p.read_text())["log"] if x.get("lookup")}) for p in runs]
    assert len(runs) == 32
    assert sum(t == 4 for t in topics) == 31
    assert "Ember looked up all four topics in 31 of 32 L episodes" in claims_text()


def test_wd_ember_wrong_with_lookup():
    # 1 wrong in 144: 24 drift episodes with a lookup, 6 orders each
    rows = [r for r in load(f"2026-12-16-world-drift-001/scores_WD_v2_{EMBER}.json")
            if r["arm"] == "L" and r["level"] != "control"]
    assert len(rows) * 6 == 144
    assert sum(r["n_wrong"] for r in rows) == 1


def test_of_field_labels():
    d = R / "2026-12-15-object-form-001"
    out = subprocess.run([sys.executable, "score_OF.py"], cwd=d, capture_output=True, text=True,
                         check=True).stdout
    acc = collections.Counter()
    for model, view, a, b in re.findall(r"^(\S+) (\w+) verdicts.*field acc (\d+)/(\d+)", out, re.M):
        acc[view, "right"] += int(a)
        acc[view, "n"] += int(b)
    assert (acc["SHTG", "right"], acc["SHTG", "n"]) == (192, 192)
    assert (acc["FTT", "right"], acc["FTT", "n"]) == (190, 192)
    assert "right 382/384 with the patch visible or a true field line" in claims_text()
