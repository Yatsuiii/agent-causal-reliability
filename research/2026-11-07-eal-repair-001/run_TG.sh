#!/bin/bash
cd "$(dirname "$0")"
for a in T U; do
  for r in "" b c; do
    PROVIDER=meta META_CAP_USD=60 TAG=TGTM1${r} python3 run.py mems_TGTM1.json $a meta
    PROVIDER=meta META_CAP_USD=60 TAG=TGTG${r} python3 run.py mems_TGTG.json $a meta
  done
  for r in b c; do
    PROVIDER=meta META_CAP_USD=60 TAG=PHXG${r} python3 run.py mems_PHXG.json $a meta
  done
done
echo finished
