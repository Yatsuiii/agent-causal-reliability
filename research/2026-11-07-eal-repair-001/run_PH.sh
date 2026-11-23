#!/bin/bash
cd "$(dirname "$0")"
for a in T U; do
  PROVIDER=meta META_CAP_USD=60 TAG=PHXG python3 run.py mems_PHXG.json $a meta
  for r in "" b c; do for v in HM1 XM1; do
    PROVIDER=meta META_CAP_USD=60 TAG=PH${v}${r} python3 run.py mems_PH${v}.json $a meta
  done; done
done
PROVIDER=meta META_CAP_USD=60 TAG=PHHD python3 run.py mems_PHHD.json T meta
echo finished
