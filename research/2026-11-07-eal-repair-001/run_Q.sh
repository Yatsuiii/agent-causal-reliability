#!/bin/bash
cd ~/.plans/research-preservation/2026-11-07-eal-repair-001
for l in 10 25 50; do for c in D M; do
  PROVIDER=meta META_CAP_USD=60 TAG=Q${l}${c} python3 run.py mems_Q${l}${c}.json U meta
done; done
echo finished
