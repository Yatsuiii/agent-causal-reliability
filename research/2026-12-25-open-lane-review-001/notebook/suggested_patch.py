import sys
s=open(sys.argv[1]).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
rep('import json, os, re, time, collections','import json, os, re, time, zlib, collections')
rep('def __init__(self, model_id, quant, device="cuda", max_new=4096):','def __init__(self, model_id, quant, device="cuda", max_new=4096, sample=True):')
rep('self.max_new = max_new; kw = {}','self.max_new = max_new; self.sample = sample; kw = {}')
rep('        out = self.model.generate(**e, max_new_tokens=self.max_new, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=self.tok.pad_token_id)',
'''        torch.manual_seed(zlib.crc32("|".join(x.get("item_id", "") for x in its).encode()))
        g = dict(do_sample=True, temperature=0.6, top_p=0.95, top_k=20) if self.sample else dict(do_sample=False, temperature=None, top_p=None, top_k=None)
        out = self.model.generate(**e, max_new_tokens=self.max_new, pad_token_id=self.tok.pad_token_id, **g)''')
rep('    return bool(re.search(rf"_?{n}\\b[^','    if re.search(rf"(?<!\\d){n}(?!\\d)", text): return True  # no sG prompt holds this number\n    return bool(re.search(rf"_?{n}\\b[^')
rep('F[k] += arg(r) == LAB[2]; M[k] += 1','F[k] += arg(r) == LAB[2] and base[r["case"], r["cell"]] != LAB[2]; M[k] += 1')
rep('F = collections.Counter(); M = collections.Counter()\n','F = collections.Counter(); M = collections.Counter(); base = {(r["case"], r["cell"]): arg(r) for r in I}\n')
rep('if k[0] == "rand" and k[1] == "sC")','if k[0] == "rand")')
rep('    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")\n',
'''    full = max([sum(c.values()) for c in C.values()] or [0]); need = dict(N1=("sG", "sC"), N2=("yG",), N3=("yT",), N4=("wE",), T1=("sG",), T2=("sG",), T3=("nG",), T4=("yG", "yT", "wE"), T5=("yC",))
    for k in list(P):
        if k[:2] in need and min(N("now" if k[0] == "N" else "think", c) for c in need[k[:2]]) < full: P.pop(k); print("  ", k, "NOT SCORED (cell not finished)")
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")
''')
open(sys.argv[2],'w').write(s)
