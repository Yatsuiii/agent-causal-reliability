#!/bin/bash
# SA: sampling agreement. One background job per cell; 5 samples per memory at SA_TEMP.
cd "$(dirname "$0")"
cell=$1; mems=$2; temp=${3:-1.0}
for s in 1 2 3 4 5; do
  SA_TEMP=$temp PROVIDER=meta META_CAP_USD=60 TAG=SA${cell}s${s} python3 sa_run.py $mems U meta
done
echo finished $cell
