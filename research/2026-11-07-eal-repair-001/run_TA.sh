#!/bin/bash
cd "$(dirname "$0")"
for r in "" b c; do
  for a in T U; do
    PROVIDER=meta META_CAP_USD=60 TAG=TAAN${r} python3 run.py mems_TAAN.json $a meta
    PROVIDER=meta META_CAP_USD=60 TAG=TAAF${r} python3 run.py mems_TAAF.json $a meta
  done
  PROVIDER=meta META_CAP_USD=60 TAG=TAAO${r} python3 run.py mems_TAAO.json T meta
done
echo finished
