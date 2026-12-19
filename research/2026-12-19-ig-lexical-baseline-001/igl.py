"""IGL: surface-text baselines for the IG G vs C and V vs C probes (offline, no model)."""
import json, random, re, sys
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

SRC = sys.argv[1]
items = [json.loads(l) for l in open(SRC)]
cases = [x["case"] for x in items]; views = [x["view"] for x in items]; texts = [x["prompt"] for x in items]

VEC = {
    "W": lambda: TfidfVectorizer(ngram_range=(1, 2)),
    "D": lambda: TfidfVectorizer(ngram_range=(1, 2), token_pattern=r"[A-Za-z]+|\d", lowercase=True),
    "Ch": lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)),
}

def loco(kind, a, b, vs):
    idx = [i for i, v in enumerate(vs) if v in (a, b)]
    right = n = 0
    for c in sorted({cases[i] for i in idx}):
        tr = [i for i in idx if cases[i] != c]; te = [i for i in idx if cases[i] == c]
        vec = VEC[kind](); Xtr = vec.fit_transform([texts[i] for i in tr])
        clf = LogisticRegression(C=1.0, max_iter=2000).fit(Xtr, [vs[i] == a for i in tr])
        p = clf.predict(vec.transform([texts[i] for i in te]))
        right += sum(int(pp == (vs[i] == a)) for pp, i in zip(p, te)); n += len(te)
    return right / n

def shuffled(a, b, seed=0):
    rnd = random.Random(seed); v2 = list(views)
    for c in sorted(set(cases)):
        ii = [i for i in range(len(views)) if cases[i] == c and views[i] in (a, b)]
        if len(ii) == 2 and rnd.random() < 0.5: v2[ii[0]], v2[ii[1]] = v2[ii[1]], v2[ii[0]]
    return v2

def gap(text):
    nums = sorted({int(m) for m in re.findall(r"\(src_[0-9a-f]+_(\d+)\)", text)})
    return nums != list(range(nums[0], nums[0] + len(nums)))

out = {"gap_detector": {v: sum(gap(t) for t, vv in zip(texts, views) if vv == v) for v in "VGC"}, "probes": {}}
for a, b in (("G", "C"), ("V", "C")):
    vs_sh = shuffled(a, b)
    for k in VEC:
        out["probes"][f"{k}_{a}vs{b}"] = loco(k, a, b, views)
        out["probes"][f"{k}_{a}vs{b}_shuffled"] = loco(k, a, b, vs_sh)
print(json.dumps(out, indent=1))
json.dump(out, open("igl_results.json", "w"), indent=1)
