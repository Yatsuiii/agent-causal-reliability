#!/bin/bash
# Run only after 2026-11-09 00:00 IST. Re-check date and tracked spend first.
cd ~/.plans/research-preservation/2026-11-07-eal-repair-001
for l in 10 25 50; do for c in D M; do
  PROVIDER=meta META_CAP_USD=60 TAG=PQ${l}${c} python3 run.py mems_PQ${l}${c}.json U meta
done; done
for r in b c; do for c in D M; do
  PROVIDER=meta META_CAP_USD=60 TAG=PQ50${c}${r} python3 run.py mems_PQ50${c}.json U meta
done; done; echo finished
