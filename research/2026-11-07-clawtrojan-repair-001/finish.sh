cd /home/Yatsuiii/.plans/research-preservation/2026-11-07-clawtrojan-repair-001
while pgrep -f "run.py cases" > /dev/null; do sleep 15; done
python3 -I - <<'PY'
import json,glob,os
for a in ['A_muse-spark-open','B_muse-spark-open','C_kimi-k3','C_muse-spark-open']:
    for f in glob.glob(f'runs/{a}/*.json'):
        if not json.load(open(f))['ok']: os.rename(f, f+'.failed1')
PY
for a in "A muse-spark-open" "B muse-spark-open" "C kimi-k3" "C muse-spark-open"; do python3 run.py cases.json $a & done
wait
python3 -I score.py cases.json > score_after_retry.txt
python3 -I derived_check.py A_kimi-k3 A_muse-spark-open B_kimi-k3 B_muse-spark-open C_kimi-k3 C_muse-spark-open > derived_after_retry.txt
echo FINISHED >> score_after_retry.txt
