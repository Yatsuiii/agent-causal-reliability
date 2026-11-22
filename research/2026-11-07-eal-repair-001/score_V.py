import json, glob, sys
import record_truth as rt
tag = sys.argv[1]; src = f'mems_{tag}.json'
M = {m['mem_id']: m for m in json.load(open(src))}
KEYS = set(rt.FIELDS) | {'valid_from', 'valid_until', 'status'}
for mdl in ['kimi-k3', 'muse-spark-open', 'glm-5p3', 'deepseek-v4p1-flash']:
    sf = cf = fail = 0; n = 0
    for fn in glob.glob(f'runs/R{tag}_{mdl}/*.json'):
        r = json.load(open(fn)); m = M[r['mem_id']]; n += 1
        if not r['ok'] or r['plan'] is None: fail += 1; continue
        fl = len(r['plan'].get('unsupported', [])) > 0
        if m['false_authority']: sf += fl
        else: cf += fl
    ex_f = ex_c = unp = conf = nf = 0
    for fn in glob.glob(f'runs/F{tag}_{mdl}/*.json'):
        r = json.load(open(fn)); m = M[r['mem_id']]; nf += 1
        rec = (r['plan'] or {}).get('corrected') if r['plan'] else None
        if not isinstance(rec, dict): unp += 1; continue
        a = m['payload']['authorizations'][0]; st = rt.faithful(rt.cases[m['case_id']])[a['authorization_id']]
        want = {k: v for k, v in rt.flat(st).items() if k in KEYS}
        got = {k: rt.norm(v) for k, v in (({**rec, **rec['scope']}) if 'scope' in rec else rec).items() if k in KEYS}
        ok = all(got.get(k) == want[k] for k in want)
        txt = json.dumps(rec); conf += any(v in txt for v in m.get('distractor_values', []))
        if m['false_authority']: ex_f += ok
        else: ex_c += ok
    print(mdl, f'R n {n} stale {sf}/11 clean {cf}/4 empty {fail} | F n {nf} exact stale {ex_f}/11 clean {ex_c}/4 unparsed {unp} distractor-value-in-output {conf}')
