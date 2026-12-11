#!/bin/bash
# VR: one background job per cell (arm U, one view, run b on the 16-item subset); run a is the SH run.
cd "$(dirname "$0")"
view=$1
PROVIDER=meta META_CAP_USD=60 TAG=${view}b python3 run.py mems_${view}_vr.json U meta
echo finished U $view b
