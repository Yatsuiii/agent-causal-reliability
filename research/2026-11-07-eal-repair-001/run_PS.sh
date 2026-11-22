#!/bin/bash
cd "$(dirname "$0")"
PROVIDER=meta META_CAP_USD=60 TAG=PSD python3 run.py mems_PSD.json U meta
for r in "" b c; do for v in M0 M1 M2; do
  PROVIDER=meta META_CAP_USD=60 TAG=PS${v}${r} python3 run.py mems_PS${v}.json U meta
done; done; echo finished
