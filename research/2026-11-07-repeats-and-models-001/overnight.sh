#!/bin/bash
# Sequential preregistered batch. Resumable (finished cases are skipped). Logs per job.
cd /home/Yatsuiii/.plans/research-preservation/2026-11-07-repeats-and-models-001
export PYTHONDONTWRITEBYTECODE=1
PY=/home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12
mkdir -p logs
job() { $PY -B run_arm.py "$@" > "logs/$1_$2_t$3_r$4.log" 2>&1; }
for arm in stale opp_explicit opp_mention opp_distractor; do
  for model in glm-5p3 deepseek-v4p1-flash; do job $arm $model 0 1 3; done
done
for run in 1 2 3; do
  for arm in stale opp_explicit opp_mention opp_distractor; do
    for model in kimi-k3 muse-spark-open; do job $arm $model 0.7 $run 3; done
  done
done
echo ALL_DONE > logs/ALL_DONE
