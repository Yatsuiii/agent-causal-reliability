#!/bin/bash
cd ~/.plans/research-preservation/2026-11-07-eal-repair-001
for r in b c; do for cell in 25M 50M 50D; do
  PROVIDER=meta META_CAP_USD=60 TAG=Q${cell}${r} python3 run.py mems_Q${cell}.json U meta
done; done; echo finished
