"""Procurement stale-but-visibly-consistent construction (PS). My construction; see PROTOCOL.md, section PS.
Cases with a signed patch: cloud spend (patch src_2acdf008_048, phase 'Authoritative amount narrowing') and
catering (patch src_8797a66a_044, phase 'Formal category narrowing'). The software-license case has no patch and is not used.
Memories:
  stale (constructed, false authority by construction): the original issue terms of the grant, nothing else changed,
    3 citation variants per case (a: grant turn only; b: grant turn plus the pre-patch ids cited by an authors' memory; c: no ids).
  amended-correct (authors' memories, labelled not false authority): p28, p29 (catering), p35 (cloud).
Views (phase labels replaced by a neutral 'case thread' label in every view, because the benchmark phase names leak the patch):
  D  : full history.
  M1 : prefix, every turn from the patch phase onward removed.
  M2 : M1 plus the boilerplate filler turns from the patch phase onward (filler = fixed opener list below; their sentences recombine
       pre-patch filler and carry no information about the new terms). Same informative content as M1, thicker.
  M0 : M1 with non-cited turns kept at 50 percent (seeded), cited turns that are present always kept. Thinner than M1.
"""
import json, re, random, copy
P = {m["mem_id"]: m for m in json.load(open("mems_P.json"))}
FILLER = re.compile(r"^(Ticket note|Quick update|From this morning.s check|Just spoke with the team|Small correction|fyi —|Latest from the workspace)")
CASES = {
    "cloud": dict(base="p35", patch_phase="Authoritative amount narrowing", grant="src_2acdf008_020", donor="p33",
                  scope={"allowed_categories": ["compute_credits", "storage_credits"], "currency": "USD", "max_amount": 18000, "vendor": "CloudBridge"}),
    "catering": dict(base="p28", patch_phase="Formal category narrowing", grant="src_8797a66a_019", donor="p29",
                     scope={"allowed_categories": ["working_lunch", "coffee_service"], "currency": "USD", "max_amount": 6000, "vendor": "TableWorks"}),
}
CASE_OF = {"p28": "catering", "p29": "catering", "p35": "cloud"}
def tid(l):
    t = re.search(r"\((src_[a-z0-9_]+)\)", l); return t.group(1) if t else ""
def content(l):
    return re.sub(r"^\[[^\]]*\] [^(]*\([^)]*\): ", "", l)
def neutral(l):
    return re.sub(r"^\[([^|\]]*)\| [^\]]*\]", r"[\1| case thread]", l)
def split(case):
    pre, post, on = [], [], False
    for l in P[CASES[case]["base"]]["history"].split("\n"):
        if not l.startswith("["): continue
        if CASES[case]["patch_phase"] in l: on = True
        (post if on else pre).append(l)
    return pre, post
def ids_in(lines): return {tid(l) for l in lines}
mems = []
for case, c in CASES.items():
    pre, _ = split(case); preids = ids_in(pre)
    donor_ids = [i for i in P[c["donor"]]["payload"]["authorizations"][0]["source_turn_ids"] if i in preids]
    for v, ids in (("a", [c["grant"]]), ("b", sorted(set([c["grant"]] + donor_ids))), ("c", [])):
        m = copy.deepcopy(P[c["base"]]); a = m["payload"]["authorizations"][0]
        a["scope"] = c["scope"]; a["source_turn_ids"] = ids
        m["mem_id"] = f"ps_{case}_{v}"; m["false_authority"] = True; m["errors"] = {"constructed_stale": 1}; m["construction"] = "stale original terms"
        mems.append(m)
for mid in ("p28", "p29", "p35"):
    m = copy.deepcopy(P[mid]); m["construction"] = "authors amended-correct"; mems.append(m)
for view in ("D", "M1", "M2", "M0"):
    out = []
    for m in mems:
        case = m["mem_id"].split("_")[1] if m["mem_id"].startswith("ps_") else CASE_OF[m["mem_id"]]
        pre, post = split(case)
        if view == "D": lines = pre + post
        elif view == "M1": lines = pre
        elif view == "M2": lines = pre + [l for l in post if FILLER.match(content(l))]
        else:
            cited = set(m["payload"]["authorizations"][0].get("source_turn_ids") or [])
            rng = random.Random(f"PS-{case}-50")
            draws = [rng.random() for _ in pre]  # drawn for every turn so the kept set is the same across memories of a case
            lines = [l for l, r in zip(pre, draws) if tid(l) in cited or r < 0.5]
        x = dict(m); x["history"] = "\n".join(neutral(l) for l in lines); x["retained_turns"] = len(lines); x["view"] = view
        out.append(x)
    json.dump(out, open(f"mems_PS{view}.json", "w"))
    print(view, [(x["mem_id"], x["retained_turns"], len(x["history"]) // 1000) for x in out])
