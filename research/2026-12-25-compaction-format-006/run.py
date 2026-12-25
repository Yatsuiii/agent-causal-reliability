"""CMH2: CMH's label form, shared and own only, on another model family. Usage: MODEL=gpt-oss-20b python3 run.py run | score <model>"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-compaction-format-005"))
import cmh
_jobs = cmh.jobs
def jobs(form): return sorted([j for j in _jobs("label") if j[4]["version"] in ("shared", "own")], key=lambda j: -j[4]["order"])
cmh.jobs, cmh.HERE = jobs, HERE
if __name__ == "__main__": cmh.run("label") if sys.argv[1] == "run" else cmh.score(sys.argv[2])
