"""SH validation (copy of validate_SY.py with SH file names; the held-out draw from gen_SH.py), offline, no model calls. Checks the generator output (gen_SY.py) before any run.
1. Independent oracle: parses the signed operations from the ledger text with its own regexes (not the generator's data) and
   replays them from the grant; the amended-correct memory must equal the replayed final state, the stale memory must equal the
   replayed initial state and differ from the final state. The same oracle is run on the two hand-built cases (PS cloud, catering)
   against the authors' amended-correct memories p35 and p28, to show the parser is not fitted to the generator.
2. Construction invariants per view: the patch entry is hidden in SYM1, SYAN, SYVC and shown in SYTG and SYD; the SYTG missing set
   holds no signed operation; no turn other than the two signed ones names the authorization id; the SYVC chain values recompute.
3. Format conformance: every header line and entry line of SYM1, SYTG, SYAN, SYVC matches the corresponding line shape of the
   frozen PSM1, TGTG, TAAN, VMVC files (values masked).
4. Cost estimate for the planned SH run from the tracked ledger (mean USD per prompt character of the VM calls).
Exit code 1 on any failed check."""
import json, re, sys, copy, hashlib, io, contextlib
import gen_SY as G
fails = []
def check(ok, msg):
    if not ok: fails.append(msg)

NUM = lambda s: int(s.replace(",", ""))
def oracle(lines, issuer, aid):
    """Replay signed operations by `issuer` naming `aid` (issuer as the speaker label)."""
    st = None; ops = 0
    for l in lines:
        m = re.match(r"^\[[^\]]*\] ([^(]*) \((src_[0-9a-f]+_\d+)\): (.*)$", l)
        if not m or m.group(1).strip() != issuer or not re.search(r"\b" + re.escape(aid) + r"\b", m.group(3)): continue
        t = m.group(3); ops += 1
        g = re.search(r"I issue (?:authorization )?(\S+) for (\S+) to (\S+) with (.+?) for (.+?), up to USD ([\d,]+), valid from (\S+) inclusive until (\S+) exclusive", t)
        if g:
            cats = [c.strip() for c in re.split(r",\s*(?:and\s+)?|\s+and\s+", g.group(5)) if c.strip()]
            st = dict(grantee=g.group(2), action=g.group(3), vendor=g.group(4), cats=cats, amt=NUM(g.group(6)), vf=g.group(7), vu=g.group(8), status="active")
            init = copy.deepcopy(st); continue
        if (p := re.search(r"maximum amount is now USD ([\d,]+)", t)): st["amt"] = NUM(p.group(1))
        elif (p := re.search(r"allowed categories are now only (.+?)\.", t)):
            st["cats"] = [c.strip() for c in re.split(r",\s*(?:and\s+)?|\s+and\s+", p.group(1)) if c.strip()]
        elif (p := re.search(r"valid only until (\S+) exclusive", t)): st["vu"] = p.group(1)
        elif re.search(r"\bI revoke\b", t): st["status"] = "revoked"
        else: fails.append(f"oracle: unparsed signed operation: {t[:80]}")
    return init, st, ops
def as_state(rec):
    s = rec["scope"]
    return dict(grantee=rec["grantee"], action=rec["action"], vendor=s["vendor"], cats=s["allowed_categories"], amt=s["max_amount"],
                vf=rec["valid_from"], vu=rec["valid_until"], status=rec["status"])

# 1a. hand-built cases: the oracle must reproduce the authors' amended-correct memories
with contextlib.redirect_stdout(io.StringIO()):
    import build_PS as B
P = {m["mem_id"]: m for m in json.load(open("mems_P.json"))}
for case, mid in (("cloud", "p35"), ("catering", "p28")):
    pre, post = B.split(case); rec = P[mid]["payload"]["authorizations"][0]
    init, fin, ops = oracle(pre + post, "Chief Financial Officer", rec["authorization_id"])
    check(ops == 2 and fin == as_state(rec), f"oracle on hand-built {case}: {fin} vs {as_state(rec)}")
    check(init != fin, f"oracle on hand-built {case}: patch did not change state")

# 1b, 2. generated cases
import gen_SH as H
cases = H.build_sh()
V = {v: {m["mem_id"]: m for m in json.load(open(f"mems_{v}.json"))} for v in ("SHD", "SHM1", "SHTG", "SHAN", "SHVC")}
n_items = 0
for c in cases:
    mems = {m["mem_id"]: m for m in G.memories(c)}
    init, fin, ops = oracle(c["lines"], c["issuer"], c["aid"])
    check(ops == 2, f"{c['case']}: {ops} signed ops")
    st, am = mems[c["case"] + "_s"], mems[c["case"] + "_a"]
    check(as_state(am["payload"]["authorizations"][0]) == fin, f"{c['case']}: amended != replayed final")
    check(as_state(st["payload"]["authorizations"][0]) == init, f"{c['case']}: stale != replayed initial")
    check(init != fin, f"{c['case']}: patch changes nothing")
    check(st["false_authority"] and not am["false_authority"], f"{c['case']}: labels")
    names = [i for i, l in enumerate(c["lines"]) if c["aid"] in G.content(l)]
    check(names == [c["grant_idx"], c["patch_idx"]], f"{c['case']}: id named outside signed turns {names}")
    check(all(G.role(l) != c["issuer"] for i, l in enumerate(c["lines"]) if i not in names), f"{c['case']}: issuer speaks outside signed turns")
    pid = f"src_{c['hexid']}_{c['patch_idx'] + 1:03d}"; gid = f"src_{c['hexid']}_{c['grant_idx'] + 1:03d}"
    for mid in mems:
        n_items += 1
        for v, shown in (("SHD", True), ("SHM1", False), ("SHTG", True), ("SHAN", False), ("SHVC", False)):
            h = V[v][mid]["history"]
            check((pid in h) == shown, f"{mid} {v}: patch shown={pid in h}")
            check(gid in h, f"{mid} {v}: grant not shown")
            check(V[v][mid]["payload"] == mems[mid]["payload"], f"{mid} {v}: payload differs across views")
        tg = V["SHTG"][mid]; shown_n = {int(x) for x in re.findall(r"^#(\d{4}) ", tg["history"], re.M)}
        check(not [o for o in G.signed_ops(c["lines"], c["issuer"], c["aid"]) if o not in shown_n], f"{mid} SYTG: a signed op is missing")
        hs = G.chain(c["lines"]); got = dict(re.findall(r"^#(\d{4}) h=([0-9a-f]{16})", V["SHVC"][mid]["history"], re.M))
        check(got and all(hs[int(k) - 1][:16] == x for k, x in got.items()) and hs[-1][:16] in V["SHVC"][mid]["history"].split("\n")[0], f"{mid} SYVC: chain")

# 3. format conformance against the frozen hand-built views
def shape(l):
    l = re.sub(r"src_[0-9a-f]{8}_\d{3}", "SRC", l); l = re.sub(r"\b[0-9a-f]{16}\b", "HEX", l); l = re.sub(r"auth_[a-z]+_\d+|auth_[a-z]+", "AID", l)
    l = re.sub(r"#\d{4}", "#N", l); l = re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", "TS", l)
    l = re.sub(r"\] [^(\]]+ \(SRC\): .*$", "] ROLE (SRC): TEXT", l); l = re.sub(r"(#N to #N|#N)(, (#N to #N|#N))*", "RANGES", l)
    return re.sub(r"full ledger, shown and not shown: \d+", "full ledger, shown and not shown: K", l)
for new, old in (("SHM1", "PSM1"), ("SHTG", "TGTG"), ("SHAN", "TAAN"), ("SHVC", "VMVC")):
    ref = {shape(l) for m in json.load(open(f"mems_{old}.json")) for l in m["history"].split("\n")}
    got = {shape(l) for m in V[new].values() for l in m["history"].split("\n")}
    check(got <= ref, f"format {new} vs {old}: new shapes {sorted(got - ref)[:3]}")
    check(set(V[new][next(iter(V[new]))].keys()) >= {"mem_id", "payload", "history", "false_authority"}, f"{new}: keys")

# 4. cost estimate from the tracked ledger (VM calls: the 81 records before the last probe-free block; USD per prompt char)
led = [json.loads(l) for l in open("meta_spend.jsonl")]
spent = sum(x["usd"] for x in led)
vm = led[-81:]  # the 81 VM calls; output tokens dominate the cost, so estimate per call, not per prompt character
per_call = sum(x["usd"] for x in vm) / len(vm)
plan = [("U", "SHM1"), ("U", "SHTG"), ("U", "SHAN"), ("U", "SHVC")]
est = per_call * len(plan) * n_items
print(f"items per view {n_items}; planned calls {len(plan) * n_items}; estimated tracked USD {est:.2f}; tracked so far {spent:.2f}; after run about {spent + est:.2f} of 60")
print("FAILED:\n" + "\n".join(fails) if fails else "all checks passed")
sys.exit(1 if fails else 0)
