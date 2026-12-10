set -x
export HF_HOME=/home/user/hfcache HF_HUB_OFFLINE=1
for r in Qwen/Qwen2.5-1.5B-Instruct HuggingFaceTB/SmolLM2-1.7B-Instruct; do
  python3 pilot.py $r runs/$(basename $r) ../2026-11-07-eal-repair-001/mems_SYD.json ../2026-11-07-eal-repair-001/mems_SHD.json ../2026-11-07-eal-repair-001/mems_SYM1.json ../2026-11-07-eal-repair-001/mems_SHM1.json
done
