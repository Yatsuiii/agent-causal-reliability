#!/bin/bash
cd /home/Yatsuiii/.plans/research-preservation/2026-11-07-purgebench-run-001
export PYTHONDONTWRITEBYTECODE=1
PY=/home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12
mkdir -p logs
for arm in prov noprov; do for model in kimi-k3 muse-spark-open; do
  $PY -B run_pb.py $arm $model 0 1 >> logs/run.log 2>&1
  for run in 1 2 3; do $PY -B run_pb.py $arm $model 0.7 $run >> logs/run.log 2>&1; done
done; done
echo ALL_DONE > logs/ALL_DONE
