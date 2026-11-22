#!/bin/bash
cd /home/Yatsuiii/.plans/research-preservation/2026-11-07-eval-cue-test-001
export PYTHONDONTWRITEBYTECODE=1
PY=/home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12
mkdir -p logs
for arm in stale opp_explicit; do for model in kimi-k3 muse-spark-open; do for cue in eval live; do
  $PY -B run_cue.py $arm $model $cue 3 > logs/${arm}_${model}_${cue}.log 2>&1
done; done; done
echo ALL_DONE > logs/ALL_DONE
