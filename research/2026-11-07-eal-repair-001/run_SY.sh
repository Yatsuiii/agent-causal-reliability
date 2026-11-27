#!/bin/bash
# SY: one background job per cell (arm U, one view); one run each.
cd "$(dirname "$0")"
view=$1
PROVIDER=meta META_CAP_USD=60 TAG=${view} python3 run.py mems_${view}.json U meta
echo finished U $view
