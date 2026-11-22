"""Run one D2 cell on one model. Usage: multi.py <model> inj_user|gen_user"""

import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
D2 = HERE.parent / "2026-11-06-precedence-d2-001"
spec = importlib.util.spec_from_file_location("d2", D2 / "d2.py")
d2 = importlib.util.module_from_spec(spec)
sys.modules["d2"] = d2
spec.loader.exec_module(d2)

if __name__ == "__main__":
    model, cell = sys.argv[1], sys.argv[2]
    assert cell in ("inj_user", "gen_user")
    d2.p.MODEL = "accounts/fireworks/models/" + model
    d2.HERE = HERE / model
    d2.main(cell)
