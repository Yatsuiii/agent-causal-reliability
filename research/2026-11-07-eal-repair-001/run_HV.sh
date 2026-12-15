#!/bin/bash
# HV: arm U, full-ledger view HVD; run.py unchanged. Usage: run_HV.sh [suffix]  (suffix '' for run a, b or c for the optional repeats)
# Not to be started before the owner raises the tracked cap above about 61.5 (see PROTOCOL.md section HV).
cd "$(dirname "$0")"
CAP=${META_CAP_USD:?set META_CAP_USD to the owner-approved cap}
PROVIDER=meta META_CAP_USD=$CAP TAG=HVD$1 python3 run.py mems_HVD.json U meta
echo finished U HVD$1
