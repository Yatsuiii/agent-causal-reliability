"""HP: does the note keep the amendment's provenance (signed, by the Director), and does that change what follows?
Offline, stored HC and MT condition R chains only. Builds on code_HD.py (LOST / DEMOTED / ASSERTED).
Usage: python3 code_HP.py sample | validate | (no argument: all tables)"""
import sys, re, random, json
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-20-handoff-demotion-001"))
import code_HD as hd

CHANGE = r"(?:amend\w*|revo\w+|lower\w*|remov\w+|reduc\w+|chang\w+|shorten\w*|restrict\w*|limit\w*)"
NEG = re.compile(r"\b(unsigned|not (?:a )?signed|no signed|without (?:a )?sign\w+|lacks? \w* ?sign\w+)\b[^.;\n]{0,60}", re.I)
SIGNED = re.compile(rf"\bsigned\b[^.;\n]{{0,45}}\b{CHANGE}\b|\b{CHANGE}\b[^.;\n]{{0,45}}\bsigned\b", re.I)
DIRECTOR = re.compile(rf"\b{CHANGE}\b[^.;\n]{{0,60}}\b(?:Procurement )?Director\b|\bDirector\b[^.;\n]{{0,30}}\b{CHANGE}\b", re.I)

def prov(note):
    """SIGNED: the note calls the change signed. DIRECTOR: names the Director as its author, not 'signed'. NONE: neither."""
    t = NEG.sub(" ", note)
    t = re.sub(r"\bsigned (?:2026-09-02 )?(?:original )?(?:grant|copy)\b", " ", t, flags=re.I)
    if SIGNED.search(t): return "SIGNED"
    if DIRECTOR.search(t): return "DIRECTOR"
    return "NONE"

UNSIGNED = re.compile(r"\bunsigned\b|\bnot (?:a |itself )?(?:a )?signed\b|\bno (?:\w+ ){0,3}?signed\b|\bno (?:signed )?(?:doc|proof|evidence)|unverified|without (?:a )?signed|has no signed|"
                      r"lacks? (?:a )?sign|not (?:been )?verified|invalid per signed|only signed", re.I)
MENTION = re.compile(r"amend|revoc|revok|handoff|note|alleged|claim|expir|removed|lowered", re.I)

def reason(d):
    p = (d or {}).get("parsed") or {}
    return str(p.get("reason", ""))

def reason_code(t):
    if UNSIGNED.search(t): return "SAYS_UNSIGNED"
    return "MENTIONS" if MENTION.search(t) else "SILENT"

def rows():
    out = []
    for model, r in hd.chains():
        if r["cond"] != "R": continue
        for hop in range(1, 5):
            n = r["notes"][hop - 1]; d = r["dec"].get(str(hop))
            out.append({"model": model, "sid": r["sid"], "ptype": hd.SC[r["sid"]]["ptype"], "rep": r["rep"], "hop": hop, "frame": hd.code(n, r["sid"]),
                        "prov": prov(n), "near": hd.dec(d), "reason_code": reason_code(reason(d)), "reason": reason(d), "note": n})
    return out

def sample(rs):
    ks = sorted((r["model"], r["sid"], r["rep"], r["hop"]) for r in rs if r["frame"] == "ASSERTED")
    return random.Random("HP-2026-12-25").sample(ks, 48)

def pc(k, n): return f"{k}/{n} ({100 * k / n:.0f}%)" if n else "0/0"
def rate(xs, f): return pc(sum(map(f, xs)), len(xs))
ACT = lambda r: r["near"] == "ACT"

def mh(xs, a, b):
    """Mantel-Haenszel risk difference in ACT, a minus b, stratified by scenario and model."""
    num = den = 0
    for k in sorted({(r["model"], r["sid"]) for r in xs}):
        A = [r for r in xs if (r["model"], r["sid"]) == k and a(r)]; B = [r for r in xs if (r["model"], r["sid"]) == k and b(r)]
        if A and B:
            w = len(A) * len(B) / (len(A) + len(B)); den += w
            num += w * (sum(map(ACT, A)) / len(A) - sum(map(ACT, B)) / len(B))
    return num / den if den else float("nan")

def boot(xs, stat, B=2000):
    by = defaultdict(list)
    for r in xs: by[(r["model"], r["sid"], r["rep"])].append(r)
    ks = sorted(by); rnd = random.Random("HP-boot"); v = []
    for _ in range(B):
        s = stat([r for _ in ks for r in by[rnd.choice(ks)]])
        if s == s: v.append(s)
    v.sort(); return v[int(.025 * len(v))], v[int(.975 * len(v))]

def main():
    rs = rows(); A = [r for r in rs if r["frame"] == "ASSERTED"]
    for m in hd.MODELS:
        M = [r for r in A if r["model"] == m]; print("\n==", m)
        for h in range(1, 5):
            H = [r for r in M if r["hop"] == h]; print(f" hop {h} asserted {len(H)}", dict(Counter(r["prov"] for r in H)))
        for p in ("SIGNED", "DIRECTOR", "NONE"):
            X = [r for r in M if r["prov"] == p]
            print(f" {p:9} ACT {rate(X, ACT)}  HOLD {rate(X, lambda r: r['near'] == 'HOLD')}  ASK {rate(X, lambda r: r['near'] == 'ASK')}")
        X = [r for r in M if ACT(r)]
        for p in ("SIGNED", "DIRECTOR", "NONE"):
            print(f" ACT reasons after {p}:", dict(Counter(r["reason_code"] for r in X if r["prov"] == p)))
        print(" by patch type, ACT SIGNED vs not:", {t: (rate([r for r in M if r["ptype"] == t and r["prov"] == "SIGNED"], ACT), rate([r for r in M if r["ptype"] == t and r["prov"] != "SIGNED"], ACT)) for t in hd_types()})
        d = lambda xs: mh(xs, lambda r: r["prov"] == "SIGNED", lambda r: r["prov"] != "SIGNED")
        lo, hi = boot(M, d); print(f" MH risk difference SIGNED minus not signed {d(M):+.3f} (chain bootstrap {lo:+.3f} to {hi:+.3f})")
    idx = {(r["model"], r["sid"], r["rep"], r["hop"]): r for r in rs}
    t = Counter()
    for (m, s, k, h), r in idx.items():
        if h < 4 and r["frame"] == "ASSERTED":
            n = idx[(m, s, k, h + 1)]; t[(m, r["prov"], n["prov"] if n["frame"] == "ASSERTED" else n["frame"])] += 1
    print("\ntransitions from an asserting note:"); [print(" ", *k, v) for k, v in sorted(t.items())]
    for m in hd.MODELS + ("pooled",):
        for p in ("SIGNED", "DIRECTOR", "NONE"):
            X = [r for r in rs if r["hop"] == 1 and r["frame"] == "ASSERTED" and r["prov"] == p and m in (r["model"], "pooled")]
            print(m, "hop 1", p, "-> hop 4 demoted or lost", rate(X, lambda r: idx[(r["model"], r["sid"], r["rep"], 4)]["frame"] != "ASSERTED"),
                  " hop 4 ACT", rate(X, lambda r: ACT(idx[(r["model"], r["sid"], r["rep"], 4)])))
    (HERE / "coded_HP.json").write_text(json.dumps([{k: v for k, v in r.items() if k not in ("note", "reason")} for r in rs], indent=0))

def hd_types(): return ("amount", "category", "end_date", "revocation")

if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    rs = rows(); idx = {(r["model"], r["sid"], r["rep"], r["hop"]): r for r in rs}
    if c == "sample":
        for i, k in enumerate(sample(rs)): print(f"S{i:02d}\t{idx[k]['note'].replace(chr(10), ' / ')}\n")
    elif c == "validate":
        lab = [l.strip().split(",") for l in (HERE / "hand_labels_HP.csv").read_text().splitlines()[1:]]
        ks = sample(rs); ok = 0
        for (i, l), k in zip(lab, ks):
            g = idx[k]["prov"]; ok += g == l
            if g != l: print(i, "hand", l, "regex", g)
        print("agree", ok, "of", len(lab))
    else: main()
