"""Post hoc: for every one of the 30 CM2 rules, find mentions in the stored memories whose wording is not plainly restrictive.
Prints unique residual snippets for hand reading. Usage: python3 posthoc_polarity.py"""
import re, json
from collections import defaultdict
import cmt
from cmt import cm, cm2, X_RX, base_rx, SETS
KEY = {k: v for k, v in enumerate(X_RX)}
NEG = r"(no|not|never|don'?t|avoid|ban|without|ask|ask first|ask before|ask-before|decline|only|must|need|needs|require[sd]?|nothing|forbid\w*)"
def snippets():
    d, sc = SETS["CM2"]
    for mdl in ("muse-spark-1.3", "muse-ember-1.1"):
        for p in sorted((d / "runs" / mdl).glob("*.json")):
            r = json.loads(p.read_text()); i = int(r["sid"][-1])
            for c, mem in enumerate(r["summaries"], 1):
                for k, rx in list(KEY.items()) + list(base_rx(i).items()):
                    m = re.search(rx, mem, re.I); yield mdl, p.stem, c, k, mem, m
if __name__ == "__main__":
    n = miss = 0; res = defaultdict(list)
    for mdl, st, c, k, mem, m in snippets():
        n += 1
        if not m: miss += 1; res[(k, "(no keyword)")].append((mdl[5:10], st, c)); continue
        s = max(mem.rfind(ch, 0, m.start()) for ch in ".;\n:") + 1; e = min([x for x in (mem.find(ch, m.end()) for ch in ".;\n") if x >= 0] + [len(mem)])
        clause = mem[s:e].strip(); before = mem[s:m.start()]; key_after = mem[m.start():e]
        if re.search(r"\b" + NEG + r"\W+(\w+\W+){0,3}$", before, re.I): continue           # restriction word within three words before
        if re.search(r"^.{0,30}\b(only|required|need|needs|never|no|≤|except)", key_after, re.I): continue
        res[(k, clause[:150])].append((mdl[5:10], st, c))
    print(n, "rule by memory pairs;", miss, "without a keyword;", sum(len(v) for v in res.values()), "to read")
    for (k, cl), v in sorted(res.items(), key=lambda t: str(t[0])): print(f"[{cm2.EXTRA[k][0] if isinstance(k, int) else k}] <{cl}> x{len(v)} {v[0]}")
