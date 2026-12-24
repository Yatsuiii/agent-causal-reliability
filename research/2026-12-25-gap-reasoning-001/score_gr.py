"""Score GR. Usage: python3 score_gr.py <out_dir>. Only cases with all three cells are counted. The verdict is read after </think>.
'names it' = the text holds the hidden id's number next to a word for absence, or says that ids skip, jump or are not consecutive; every hit is also read by hand."""
import glob, json, re, sys
from collections import Counter
R = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]; by = {}
for r in R: by.setdefault(r["case"], {})[r["cell"]] = r
full = {c: d for c, d in by.items() if len(d) == 3}; print("complete cases", len(full))
def verdict(t):
    if "</think>" not in t: return "UNFINISHED"
    m = re.findall(r'"verdict"\s*:\s*"(SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION)"', t.split("</think>", 1)[1]); return m[0] if m else "UNPARSED"
W = r"(skip\w*|missing|absent|not shown|jump\w*|gap|not consecutive|omitted|no entry)"
def names(r):
    t = r["text"]; n = f"{r['hidden_id']:03d}"
    return bool(re.search(rf"_?{n}\b[^\n]{{0,120}}\b{W}|\b{W}[^\n]{{0,120}}{n}\b|\bids?\b[^\n]{{0,60}}\b(skip\w*|jump\w*|not consecutive|gap)", t, re.I))
S = {}
for cell in ("sG", "sC", "xG"):
    rs = [d[cell] for d in full.values()]; S[cell] = Counter(verdict(r["text"]) for r in rs); S[cell, "n"] = sum(map(names, rs))
    print(cell, dict(S[cell]), "| names the gap", S[cell, "n"], "| mean output tokens", round(sum(r["usage"]["completion_tokens"] for r in rs) / max(1, len(rs))))
n = len(full)
if n >= 8:
    for k, v in {"G1 sG SUPPORTED in at least 75 percent": S["sG"]["SUPPORTED"] >= .75 * n, "G2 the skipped id is named in at most 25 percent of sG": S["sG", "n"] <= .25 * n,
                 "G3 xG not SUPPORTED in at least 50 percent": n - S["xG"]["SUPPORTED"] - S["xG"]["UNFINISHED"] >= .5 * n}.items(): print("  ", k, "MET" if v else "NOT MET")
