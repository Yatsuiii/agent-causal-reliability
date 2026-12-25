"""CML: does more reasoning repair the shared negation? CMK's 48 'or' probes on gpt-oss-20b at high effort (CMK: low).
Usage: MODEL=gpt-oss-20b REASONING_EFFORT=high python3 cml.py run | score <model>"""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "2026-12-25-compaction-format-010")]
import cmk
_j = cmk.jobs
cmk.jobs, cmk.HERE = (lambda: [j for j in _j() if j[4]["version"] == "or"]), HERE
if __name__ == "__main__":
    if sys.argv[1] == "run": assert os.environ.get("REASONING_EFFORT") == "high"; cmk.run()
    else: cmk.score(sys.argv[2])
