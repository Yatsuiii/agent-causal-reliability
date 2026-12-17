"""Parallel harness used for the MT diagnosis pass (2026-12-17): runs fp2_more.diag unchanged over a shard of
episode files via symlinks, so several workers never write the same file. Prompts, effort and parsing are fp2_more.py's.
Usage: MODEL=muse-spark-1.3 META_CAP_USD=90 python3 diag_parallel.py K N   (worker K of N)"""
import sys, os
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import fp2_more
k, n = int(sys.argv[1]), int(sys.argv[2])
model = os.environ["MODEL"]
sh = Path(f"/tmp/shard{k}"); dd = sh / "runs_fp2" / model; dd.mkdir(parents=True, exist_ok=True)
files = sorted((D / "runs_fp2" / model).glob("fp2*.json"))
for i, f in enumerate(files):
    if i % n == k and not (dd / f.name).exists():
        (dd / f.name).symlink_to(f)
fp2_more.HERE = sh
fp2_more.diag()
