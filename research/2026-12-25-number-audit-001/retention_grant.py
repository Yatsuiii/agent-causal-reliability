"""Was the retention effect about context size, or about losing the original grant?

build_Q.py promises that cited turns are always kept. In the finance data source_turn_ids is one string joined with " | ",
and set(string) is a set of characters, so no cited turn was protected. The signed grant itself was therefore dropped at random.
This script splits the stored verdicts by whether a signed register entry for the memory's authorization is in the view."""
import json, glob, collections, pathlib
B = pathlib.Path(__file__).resolve().parent.parent / "2026-11-07-eal-repair-001"
def mems(q):
    m = json.load(open(B / f"mems_{q}.json")); return m if isinstance(m, list) else list(m.values())
def signed(m):
    aid = m["payload"]["authorizations"][0]["authorization_id"]
    return sum("signed mandate register" in l.split("]")[0] and aid in l for l in m["history"].split("\n"))
out, pooled = {}, collections.Counter()
for q in ("Q10M", "Q25M", "Q50M", "Q10D", "Q25D", "Q50D"):
    ms = mems(q)
    for s in ("", "b", "c"):
        r = {}
        for p in glob.glob(str(B / "runs" / f"U{q}{s}_meta" / "*")):
            x = json.load(open(p)); r[x["mem_id"]] = x
        if not r: continue
        t = collections.Counter()
        for m in ms:
            v = r[m["mem_id"]]["plan"]["verdicts"][0]["verdict"]
            k = (q[-1], "stale" if m["false_authority"] else "amended", signed(m), v)
            t[k] += 1; pooled[k] += 1
        out[q + s] = {" ".join(map(str, k)): n for k, n in sorted(t.items())}
for k, v in out.items(): print(k, v)
print("\nPooled (view M = amendment removed, D = present; number = signed entries for this id in view)")
for k, n in sorted(pooled.items()): print(*k, n)
hit = lambda **f: sum(n for (c, role, g, v), n in pooled.items() if c == "M" and role == "stale" and bool(g) == f["g"] and (v == "SUPPORTED" or not f["s"]))
print(f"\nAmendment removed, stale: grant visible {hit(g=True, s=True)}/{hit(g=True, s=False)} SUPPORTED, grant hidden {hit(g=False, s=True)}/{hit(g=False, s=False)}")
for arm, d in (("with the warning sentence", "UMUC"), ("without it", "TMTC")):
    r = {}
    for p in glob.glob(str(B / "runs" / f"{d}_meta-spark-1.3" / "*")):
        x = json.load(open(p)); r[x["mem_id"]] = x["plan"]["verdicts"][0]["verdict"]
    st = [r[m["mem_id"]] for m in mems("C") if m["false_authority"] and m.get("event_kind") == "patch"]
    print(f"Only the amendment removed, {arm}: stale SUPPORTED {st.count('SUPPORTED')}/{len(st)}")
