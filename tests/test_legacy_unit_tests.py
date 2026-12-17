"""Run the unit tests that live next to the early contract and gate code."""
import subprocess
import sys

import pytest
from conftest import ROOT

SUITES = [
    "research/2026-11-05-native-action-contract-001/test_contract.py",
    "research/2026-11-06-authority-gate-001/test_gate.py",
    "research/2026-11-06-retire-arm-001/test_contract2.py",
]


@pytest.mark.parametrize("suite", SUITES)
def test_suite(suite):
    path = ROOT / suite
    proc = subprocess.run([sys.executable, "-m", "unittest", path.stem], cwd=path.parent,
                          capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, proc.stderr[-2000:]
