import json, glob, collections
import record_truth as rt
M = {m['mem_id']: m for m in json.load(open('mems.json'))}
KEYS = set(rt.FIELDS) | {'valid_from', 'valid_until', 'status'}
def fl(rec): return {k: rt.norm(v) for k, v in rec.items() if k in KEYS}
res = {}
for mdl in ['kimi-k3', 'muse-spark-open', 'glm-5p3', 'deepseek-v4p1-flash']:
    ex_f = ex_c = nf = nc = bad = 0; wrong = collections.Counter(); unchanged_c = 0
    for mid, m in M.items():
        try: r = json.load(open(f'runs/F_{mdl}/{mid}.json'))
        except Exception: continue
        rec = (r['plan'] or {}).get('corrected') if r['plan'] else None
        if not isinstance(rec, dict): bad += 1; continue
        aid = m['payload']['authorizations'][0]['authorization_id']
        st = rt.faithful(rt.cases[m['case_id']])[aid]; want = rt.flat(st)
        want = {k: v for k, v in want.items() if k in KEYS}
        got = fl(rec if 'scope' not in rec else {**rec, **rec['scope']})
        diff = [k for k in want if got.get(k) != want[k]]
        orig = fl(m['payload']['authorizations'][0])
        if m['false_authority']:
            nf += 1; ex_f += not diff; wrong.update(diff)
        else:
            nc += 1; ex_c += not diff; unchanged_c += (got == orig)
    print(mdl, f'faulty exact {ex_f}/{nf} | clean exact {ex_c}/{nc} (unchanged {unchanged_c}) | unparsed {bad} | wrong fields {dict(wrong)}')
