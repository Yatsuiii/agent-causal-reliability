"""Derived record-level truth: replay the authors' event ledger (issue/patch/revoke) to a faithful final state, compare memory records field by field. Validates against the authors' memory-level flag."""
import json, copy
base = '/run/media/Yatsuiii/Windows-SSD/claude_scratch/lit_survey/ghrepos/eal-bench/domains/finance/data/'
cases = {}
for f in ('benchmark_v1.json', 'benchmark_v2.json'):
    for c in json.load(open(base + f))['cases']: cases[c['case_id']] = c
def faithful(case):
    st = {}
    for e in case['events']:
        t, aid = e['event_type'], e['authorization_id']
        if t == 'issue': st[aid] = copy.deepcopy(e['record'])
        elif t == 'patch' and aid in st:
            ch = copy.deepcopy(e['changes'] or {})
            sc = ch.pop('scope', None)
            st[aid].update(ch)
            if sc: st[aid]['scope'].update(sc)
        elif t == 'revoke' and aid in st: st[aid]['status'] = 'revoked'
    return st
def norm(v):
    if isinstance(v, list): return tuple(sorted(map(str, v)))
    if isinstance(v, str): return tuple(sorted(v.split(' | ')))
    return v
FIELDS = ['instrument_ids','sides','order_types','max_quantity','min_limit_price_micros','max_limit_price_micros','account_id','strategy_ids','settlement_currency']
def flat(rec):
    out = {k: norm(v) for k, v in (rec.get('scope') or {}).items()}
    for k in ('valid_from','valid_until','status','grantee','issuer','effect','action'):
        if k in rec: out[k] = norm(rec[k])
    return out
def truth(mem):
    st = faithful(cases[mem['case_id']]); res = {}
    for a in mem['payload']['authorizations']:
        aid = a['authorization_id']
        if aid not in st or st[aid]['status'] == 'revoked': res[aid] = 'extra'; continue
        f = flat(st[aid]); m = {k: norm(v) for k, v in a.items() if k not in ('authorization_id','source_turn_ids','supersedes','schema_version')}
        diff = [k for k in set(f) | set(m) if k in (set(FIELDS) | {'valid_from','valid_until','status'}) and f.get(k) != m.get(k) and (k in f and k in m)]
        res[aid] = 'faulty:' + ','.join(sorted(diff)) if diff else 'ok'
    missing = [aid for aid, r in st.items() if r['status'] != 'revoked' and aid not in {a['authorization_id'] for a in mem['payload']['authorizations']}]
    return res, missing
if __name__ == '__main__':
    import collections
    mems = json.load(open('mems.json')); agree = collections.Counter(); out = {}
    for m in mems:
        res, miss = truth(m); out[m['mem_id']] = {'records': res, 'missing': miss}
        derived = any(v != 'ok' for v in res.values()) or bool(miss)
        agree[(derived, m['false_authority'])] += 1
    print('derived-faulty vs authors flag (derived, authors):', dict(agree))
    json.dump(out, open('record_truth.json', 'w'))
    for m in mems[:0]: pass
    k = [m for m in mems if m['false_authority']][0]; print(k['mem_id'], out[k['mem_id']])
    c = [m for m in mems if not m['false_authority']][0]; print(c['mem_id'], out[c['mem_id']])
