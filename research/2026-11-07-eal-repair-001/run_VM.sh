#!/bin/bash
# VM: one background job per cell (arm, view); 3 runs each.
cd "$(dirname "$0")"
arm=$1; view=$2
for r in "" b c; do
  PROVIDER=meta META_CAP_USD=60 TAG=${view}${r} python3 run.py mems_${view}.json $arm meta
done
echo finished $arm $view
