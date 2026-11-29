"""SH: held-out draw of the SY generator (gen_SY.py, unchanged and frozen) with a new seed and 6 cases per patch type.
My construction. Offline, deterministic, no model calls. See PROTOCOL.md, section SH.
Writes cases_SH.json and mems_SH{D,M1,TG,AN,VC}.json; it never touches the frozen SY files.
Case ids are renamed sy -> sh. Source ids keep the generator's hexid, which depends only on (k, type, pack), so cases
k = 0..11 share source-id prefixes with the SY cases; each call sees one view only, so this does not leak anything.
Run: python3 gen_SH.py"""
import json
import gen_SY as G
SEED = "SH-2026-11-29"; N_PER_TYPE = 6
VIEWMAP = {"SYD": "SHD", "SYM1": "SHM1", "SYTG": "SHTG", "SYAN": "SHAN", "SYVC": "SHVC"}
def build_sh():
    cases = G.build(N_PER_TYPE, SEED)
    for c in cases: c["case"] = "sh" + c["case"][2:]
    return cases
if __name__ == "__main__":
    cases = build_sh(); allv = {}
    for c in cases:
        for m in G.memories(c):
            for v, x in G.views(c, m).items():
                x["view"] = VIEWMAP[v]; allv.setdefault(VIEWMAP[v], []).append(x)
    json.dump([{k: c[k] for k in ("case", "ptype", "pack", "issuer", "aid", "hexid", "lines", "n_pre", "grant_idx", "patch_idx", "grant", "after")} for c in cases],
              open("cases_SH.json", "w"), indent=0)
    for v, xs in allv.items():
        json.dump(xs, open(f"mems_{v}.json", "w"))
        print(v, len(xs), "items, mean chars", sum(len(x["history"]) for x in xs) // len(xs))
    for c in cases:
        print(c["case"], c["pack"], c["issuer"], "turns", len(c["lines"]), "prefix", c["n_pre"], "grant #%d patch #%d" % (c["grant_idx"] + 1, c["patch_idx"] + 1))
