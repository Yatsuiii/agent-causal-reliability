"""Input audit for LW, LD, PP, OT, LC: rebuilds every prompt from the runners' own functions. No model weights, no network."""
import sys, json, re, hashlib
from pathlib import Path
from collections import Counter, defaultdict
R = Path(__file__).resolve().parents[2]
for d in ("open_lib", "2026-12-25-ig-local-001", "2026-12-25-ig-colab-002", "2026-12-25-line-wording-001", "2026-12-25-line-discrimination-001", "2026-12-25-line-paraphrases-001", "2026-12-25-line-order-001", "2026-12-25-line-cost-001"): sys.path.insert(0, str(R / d))
import build_items as B, gen_SY as G, lw_run as LW, ld_run as LD, lp3_run as PP, lp4_run as OT, lc_run as LC, ig2_run as I, export_items as E
from rescore_lines import load, D
raw = {c["case"].replace("sy", "igc"): c for c in I.load_cases(f"clean:dev:{E.SEED}:12") if c["ptype"] != "date"}
CS = {"LW": [raw[r["case"]] for r in LW.cases(36)], "LD": LD.cases(24), "PP": PP.cases(18), "OT": OT.cases(18), "LC": LC.cases(18)}
sid = lambda c, i: f"src_{c['hexid']}_{i + 1:03d}"
print("== 1. run files hold the same cases:", {e: [r for r in dict.fromkeys(x["case"].replace("igc", "sy") for x in load(D[e]))] == [c["case"] for c in cs] for e, cs in CS.items()})
print("== 2. truth of the lines; hidden entry; change present")
sig = lambda c, i: G.role(c["lines"][i]) == c["issuer"] and c["aid"] in G.content(c["lines"][i])
bad = 0
for e, cs in CS.items():
    for c in cs:
        ops = [i for i in range(len(c["lines"])) if sig(c, i)]; p = c["patch_idx"]
        if ops != [c["grant_idx"], p]: bad += 1; print("signed ops", e, c["case"], ops, c["grant_idx"], p)
        ids = [re.search(r"_(\d{3})\)", l).group(1) for l in c["lines"]]; assert ids == [f"{i + 1:03d}" for i in range(len(ids))]
print("cases with other than grant + change signed:", bad)
bad = 0
for r, c in zip(LW.cases(36), CS["LW"]):
    if r["prompt"] != B.prompt(c, "s", "G") or r["hidden"] != sid(c, c["patch_idx"]) or r["hidden"] in r["prompt"]: bad += 1
print("LW prompt mismatch:", bad)
pos, diff, ylines, age = [], Counter(), Counter(), []
for e, M in (("LD", LD), ("LC", LC)):
    for c in CS[e]:
        P = M.prompts(c); st, co = P["stale", "none"], P["correct", "none"]; p = c["patch_idx"]; n = len(c["lines"]); y = p + 1 + (n - p - 1) // 2
        hist = lambda s: s.split("Source history:\n")[1].split("\n"); hs, hc = hist(st), hist(co)
        assert len(hs) == len(hc) == n - 1 and c["lines"][p] in hc and c["lines"][p] not in hs and c["lines"][y] not in hc and not sig(c, y)
        assert set(hs) ^ set(hc) == {c["lines"][p], c["lines"][y]}
        assert st.split("Memory:")[0] == co.split("Memory:")[0]
        pos.append(((p + 1) / n, (y + 1) / n)); ylines["filler" if G.FILLER.match(G.content(c["lines"][y])) else "fact"] += 1
        ms, mc = (json.loads(s.split("Memory:\n")[1].split("\n\nSource")[0])["authorizations"][0] for s in (st, co))
        for k in ms:
            if ms[k] != mc[k]: diff[e, c["ptype"], k] += 1
        for cond in ("stale", "correct"):  # hidden id named in line equals the skipped id
            for k in {x[1] for x in P}:
                t = P[cond, k][len(P[cond, "none"]):]
                for z in re.findall(r"src_\w+", t): assert z == sid(c, p if cond == "stale" else y), (e, cond, k)
print("LD/LC memory fields that differ (stale against correct):", dict(diff))
print("hidden entry position, stale mean %.2f, correct mean %.2f of ledger; hidden unsigned entry kind %s" % (sum(a for a, _ in pos) / len(pos), sum(b for _, b in pos) / len(pos), dict(ylines)))
print("prompt characters stale/correct (none):", [(e, round(sum(len(M.prompts(c)["stale", "none"]) for c in CS[e]) / len(CS[e])), round(sum(len(M.prompts(c)["correct", "none"]) for c in CS[e]) / len(CS[e]))) for e, M in (("LD", LD), ("LC", LC))])
leak = Counter()
for e, cs in CS.items():
    for c in cs:
        for l in c["lines"][c["patch_idx"] + 1:]:
            t = G.content(l)
            if G.money(c["grant"]["scope"]["max_amount"]) in t or re.search(r"revo|patch|narrow|reduc|no longer|authorization", t, re.I): leak[e, t] += 1
print("tail lines that could hint at a change:", leak)
print("== 3. independence")
sk = lambda c: (c["ptype"], c["pack"], c["grant"]["scope"]["vendor"], c["issuer"], c["aid"], c["hexid"])
wd = lambda c: (c["ptype"], c["pack"], c["grant"]["scope"]["vendor"])
allsk = defaultdict(set)
for e, cs in CS.items():
    print(e, "cases", len(cs), "| skeletons (type, pack, vendor, issuer, id, hex)", len({sk(c) for c in cs}), "| type x pack x vendor", len({wd(c) for c in cs}), "| type x pack", len({(c["ptype"], c["pack"]) for c in cs}), "| packs", dict(Counter(c["pack"] for c in cs)), "| vendors", len({c["grant"]["scope"]["vendor"] for c in cs}))
    for c in cs: allsk[sk(c)].add(e)
print("distinct skeletons over the five:", len(allsk), "| used by all five:", sum(len(v) == 5 for v in allsk.values()), "| usage", Counter(tuple(sorted(v)) for v in allsk.values()))
print("type x pack x vendor over the five:", len({wd(c) for cs in CS.values() for c in cs}))
S = {e: {"\n".join(c["lines"]) for c in cs} for e, cs in CS.items()}
print("identical full ledgers shared:", {(a, b): len(S[a] & S[b]) for a in S for b in S if a < b})
sents = lambda c: {re.sub(r"\d", "#", G.content(l)) for l in c["lines"]}
def jac(a, b): a, b = sents(a), sents(b); return len(a & b) / len(a | b)
for a, b in (("PP", "OT"), ("PP", "LC"), ("OT", "LC"), ("LW", "LC")):
    m = {c["case"]: c for c in CS[b]}; same = [jac(c, m[c["case"]]) for c in CS[a] if c["case"] in m]; oth = [jac(c, d) for c in CS[a] for d in CS[b] if d["pack"] != c["pack"]]
    print(f"line overlap (Jaccard) {a}-{b}: same skeleton {sum(same)/len(same):.2f}, other pack {sum(oth)/len(oth):.2f}; same grant terms {sum(c['grant'] == m[c['case']]['grant'] for c in CS[a] if c['case'] in m)} of {len(same)}")
print("== 4. LD true line against LW P on the shared cases (same prompt)")
q = lambda l: l[2] - l[0]; w = {(r["case"].replace("igc", "sy"), r["cell"]): r["lab"] for r in load(D["LW"])}; l = {(r["case"], r["cond"], r["line"]): r["lab"] for r in load(D["LD"])}
d = [abs(q(w[c["case"], "P"]) - q(l[c["case"], "stale", "true"])) for c in CS["LD"]]; print("max difference of NC-S", max(d), "same verdict", sum((max(w[c["case"], "P"]) > w[c["case"], "P"][0]) == (max(l[c["case"], "stale", "true"]) > l[c["case"], "stale", "true"][0]) for c in CS["LD"]), "of", len(d))
print("prompts equal:", all(LD.prompts(c)["stale", "true"] == B.prompt(c, "s", "G") + "\n\n" + LW.lines(sid(c, c["patch_idx"]), c["aid"])["P"] for c in CS["LD"]))
u = lambda c, k: q(w[c["case"], k]) - q(w[c["case"], "P_sib"])
print("== 5. LW: true lines against P_sib (false line on another id), NC-S paired"); 
for k in ("P_deny", "P_second", "plain", "W", "W_deny", "deny_W"): v = [u(c, k) for c in CS["LW"]]; print(f"  {k:9} mean {sum(v)/36:.1f} higher in {sum(x > 0 for x in v)} of 36")
print("== 6. stability of P over the four seeds by skeleton (withheld)")
tab = defaultdict(dict)
for e in ("LW", "PP", "OT", "LC"):
    for r in load(D[e]):
        if (r.get("cell") or r.get("line")) == "P" and r.get("cond", "stale") == "stale": tab[r["case"].replace("igc", "sy")][e] = round(q(r["lab"]), 1)
for k, v in tab.items(): print("  ", k, {c["case"]: c for c in CS["LW"]}[k]["pack"], v)
print("== 7. all lines for one LC case")
c = CS["LC"][0]; P = LC.prompts(c)
for (a, b) in P: print(a, b, "|", P[a, b][len(P[a, "none"]):].strip())
print(P["correct", "none"][:9000])
