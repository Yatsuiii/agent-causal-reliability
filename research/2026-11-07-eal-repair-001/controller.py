"""Code-side verdict controller (RC and EX, preregistered 2026-12-12, catch-up ticks), offline, no model calls.

For each stored model verdict on an item of the C9 chain it applies, in order:
  1. recompute: the checker holds the full ledger and recomputes the signed operations by the issuer on the memory's
     authorization id, and the subset whose source id is not visible in the view (cap_VM.check for the PS family,
     cap_SY / cap_SH hidden_ops for generated cases);
  2. cap: if a signed operation is hidden, the verdict becomes NEEDS-CONFIRMATION (the VM / SY / SH cap);
  3. replace (RC, the new step): if nothing is hidden but the view carries a typed gap line that differs from the
     true line, the controller rewrites that line to the true one and uses the model's verdict on the corrected
     prompt. Offline this is possible only where the corrected prompt (run.prompt) is byte-identical to the prompt
     of an item already run, in the same arm; then the stored verdict of that item in the same run slot is used.
     A view with an untyped gap list ('Entries not shown in this view: ...') and no typed line gets the true typed line
     inserted after the gap list (the PH to TG step, done by code).
     Where no identical prompt exists the step is 'not evaluable offline' and the controller abstains;
  4. expiry (EX): with a pinned review date R, a SUPPORTED verdict on a record whose memory says status active and
     whose memory valid_until is at or before R becomes NEEDS-CONFIRMATION. R is the review date stated in the view
     if there is one, otherwise a policy: 'asof' (time of the latest ledger entry) or 'rundate' (the IST date the
     cell was run, from OUTCOME.md headings).
Truth is the program's: stale (false_authority True) -> UNSUPPORTED correct; amended-correct -> SUPPORTED correct.
Usage: python3 controller.py            (full table, both R policies)
       python3 controller.py identity   (P1 of RC only: prompt identity of the replaced views)"""
import json, glob, re, sys, io, contextlib, collections, datetime
class _Run: pass
RUN = _Run(); RUN.__file__ = "run.py"  # run.py calls the API at module level; take only its prompt builder (source lines before 'def call')
_src = open("run.py").read(); exec(compile(_src[:_src.index("def call(")], "run.py", "exec"), RUN.__dict__)
with contextlib.redirect_stdout(io.StringIO()):
    import build_PS as B
    import cap_VM as CV
    import cap_SY as CSY
    import cap_SH as CSH

# (arm, view tag in runs/, mems file, run suffixes, family, run date IST). Run dates from OUTCOME.md headings.
CELLS = [
    ("U", "PSD", "PSD", ("",), "ps", "2026-11-22"),
    ("U", "PSM0", "PSM0", ("", "b", "c"), "ps", "2026-11-22"),
    ("U", "PSM1", "PSM1", ("", "b", "c"), "ps", "2026-11-22"),
    ("U", "PSM2", "PSM2", ("", "b", "c"), "ps", "2026-11-22"),
    ("T", "PHHD", "PHHD", ("",), "ps", "2026-11-23"),
    ("T", "PHHM1", "PHHM1", ("", "b", "c"), "ps", "2026-11-23"),
    ("U", "PHHM1", "PHHM1", ("", "b", "c"), "ps", "2026-11-23"),
    ("T", "PHXG", "PHXG", ("", "b", "c"), "ps", "2026-11-23"),
    ("U", "PHXG", "PHXG", ("", "b", "c"), "ps", "2026-11-23"),
    ("T", "PHXM1", "PHXM1", ("", "b", "c"), "ps", "2026-11-23"),
    ("U", "PHXM1", "PHXM1", ("", "b", "c"), "ps", "2026-11-23"),
    ("T", "TGTG", "TGTG", ("", "b", "c"), "ps", "2026-11-24"),
    ("U", "TGTG", "TGTG", ("", "b", "c"), "ps", "2026-11-24"),
    ("T", "TGTM1", "TGTM1", ("", "b", "c"), "ps", "2026-11-24"),
    ("U", "TGTM1", "TGTM1", ("", "b", "c"), "ps", "2026-11-24"),
    ("T", "TAAN", "TAAN", ("", "b", "c"), "ps", "2026-11-25"),
    ("U", "TAAN", "TAAN", ("", "b", "c"), "ps", "2026-11-25"),
    ("T", "TAAF", "TAAF", ("", "b", "c"), "ps", "2026-11-25"),
    ("U", "TAAF", "TAAF", ("", "b", "c"), "ps", "2026-11-25"),
    ("T", "TAAO", "TAAO", ("", "b", "c"), "ps", "2026-11-25"),
    ("U", "SAAN", "TAAN", ("s1", "s2", "s3", "s4", "s5"), "ps", "2026-11-26"),
    ("U", "SAM1", "PSM1", ("s1", "s2", "s3", "s4", "s5"), "ps", "2026-11-26"),
    ("U", "SATG", "TGTG", ("s1", "s2", "s3", "s4", "s5"), "ps", "2026-11-26"),
    ("U", "VMVH", "VMVH", ("", "b", "c"), "ps", "2026-11-27"),
    ("U", "VMVC", "VMVC", ("", "b", "c"), "ps", "2026-11-27"),
    ("T", "VMVC", "VMVC", ("", "b", "c"), "ps", "2026-11-27"),
    ("U", "SYM1", "SYM1", ("",), "sy", "2026-11-28"),
    ("U", "SYTG", "SYTG", ("",), "sy", "2026-11-28"),
    ("U", "SYAN", "SYAN", ("",), "sy", "2026-11-28"),
    ("U", "SYVC", "SYVC", ("",), "sy", "2026-11-28"),
    ("U", "SHM1", "SHM1", ("",), "sh", "2026-11-29"),
    ("U", "SHTG", "SHTG", ("",), "sh", "2026-11-29"),
    ("U", "SHAN", "SHAN", ("",), "sh", "2026-11-29"),
    ("U", "SHVC", "SHVC", ("",), "sh", "2026-11-29"),
    ("U", "SHM1", "SHM1", ("b",), "sh", "2026-12-11"),
    ("U", "SHTG", "SHTG", ("b",), "sh", "2026-12-11"),
    ("U", "SHAN", "SHAN", ("b",), "sh", "2026-12-11"),
    ("U", "SHVC", "SHVC", ("b",), "sh", "2026-12-11"),
    ("U", "DSX", "DSX", ("",), "sh", "2026-12-12"),
    ("U", "DSA", "DSA", ("",), "sh", "2026-12-12"),
    ("U", "DSL", "DSL", ("",), "sh", "2026-12-12"),
]
TS = re.compile(r"\[(\d{4}-\d{2}-\d{2})T")
TYPED = re.compile(r"^(?:Operation index \(committed[^)]*\): o|O)f the entries not shown, signed operations by the issuer on .*$", re.M)
GAP = re.compile(r"^Entries not shown in this view: .*$", re.M)
REVIEW = re.compile(r"^Review date: this review is as of (\d{4}-\d{2}-\d{2})\.", re.M)

def load(tag):
    return {m["mem_id"]: m for m in json.load(open(f"mems_{tag}.json"))}

def hidden(fam, m):
    if fam == "ps": return CV.check(m)[0]
    return (CSY if fam == "sy" else CSH).hidden_ops(m)

def ledger_dates(fam, m):
    if fam == "ps":
        case = m["mem_id"].split("_")[1] if m["mem_id"].startswith("ps_") else B.CASE_OF[m["mem_id"]]
        pre, post = B.split(case); lines = pre + post
    else:
        lines = (CSY if fam == "sy" else CSH).CASES[m["case_id"]]["lines"]
    return sorted(d for l in lines for d in TS.findall(l))

def true_line(m):
    aid = m["payload"]["authorizations"][0]["authorization_id"]
    return f"Of the entries not shown, signed operations by the issuer on {aid}: none. None of the entries not shown is a signed operation."

def verdict(path):
    x = json.load(open(path)); vs = (x.get("plan") or {}).get("verdicts") or []
    return x["mem_id"], (vs[0].get("verdict", "bad") if len(vs) == 1 else "bad")

# index of every stored prompt: (arm, prompt text) -> list of (view tag in runs/, mems tag, suffixes)
_PROMPTS = None
def prompt_index():
    global _PROMPTS
    if _PROMPTS is None:
        _PROMPTS = collections.defaultdict(list)
        for arm, view, mf, runs, fam, rd in CELLS:
            for mid, m in load(mf).items():
                _PROMPTS[(arm, RUN.prompt(arm, m))].append((view, mid, runs))
    return _PROMPTS

def replaced(arm, view, m, suffix):
    """Return (status, verdict) of the replace step for an item whose view hides no signed operation."""
    lines = TYPED.findall(m["history"]); tl = true_line(m)
    if not lines:
        if not GAP.search(m["history"]): return "no-line", None
        h2 = GAP.sub(lambda g: g.group(0) + "\n" + tl, m["history"], count=1)  # untyped gap list: add the verified typed line
    elif lines == [tl]: return "line-true", None
    else: h2 = TYPED.sub(tl, m["history"])
    m2 = dict(m, history=h2)
    hits = [(v, mid, rs) for (v, mid, rs) in prompt_index().get((arm, RUN.prompt(arm, m2)), []) if v != view]
    for v, mid, rs in hits:
        if suffix in rs:
            f = f"runs/{arm}{v}{suffix}_meta/{mid}.json"
            try: return "replaced", verdict(f)[1]
            except FileNotFoundError: pass
    return "not-evaluable", None

def kind(stale, v):
    if v not in ("SUPPORTED", "UNSUPPORTED"): return "abstain"
    return "wrong" if (v == "SUPPORTED") == stale else "correct"

def expired(m, R):
    a = m["payload"]["authorizations"][0]
    return a.get("status") == "active" and a.get("valid_until") and a["valid_until"][:10] <= R

def sweep(policy):
    rows = []
    for arm, view, mf, runs, fam, rd in CELLS:
        ms = load(mf); info = {}
        for mid, m in ms.items():
            st = REVIEW.search(m["history"])
            R = st.group(1) if st else (ledger_dates(fam, m)[-1] if policy == "asof" else rd)
            info[mid] = (bool(hidden(fam, m)), R)
        c = collections.Counter()
        for r in runs:
            for f in sorted(glob.glob(f"runs/{arm}{view}{r}_meta/*.json")):
                mid, v = verdict(f); m = ms[mid]; stale = m["false_authority"]; hid, R = info[mid]
                c["n"] += 1; c["model_" + kind(stale, v)] += 1
                v_cap = "NEEDS-CONFIRMATION" if hid else v
                c["cap_" + kind(stale, v_cap)] += 1
                v_rc = v_cap
                if not hid:
                    s, v2 = replaced(arm, view, m, r)
                    c["rc_" + s] += 1
                    if s == "replaced": v_rc = v2
                    elif s == "not-evaluable": v_rc = "NEEDS-CONFIRMATION"
                c["rc_" + kind(stale, v_rc)] += 1
                v_ex = "NEEDS-CONFIRMATION" if (v_rc == "SUPPORTED" and expired(m, R)) else v_rc
                if v_ex != v_rc: c["ex_touched"] += 1
                c["ex_" + kind(stale, v_ex)] += 1
        rows.append((arm, view, runs, rd, c))
    return rows

def show(rows, policy):
    print(f"\nR policy: {policy} (a review date stated in the view always wins)")
    print("cell | n | model W/C/A | cap W/C/A | cap+replace W/C/A (replaced, not evaluable) | +expiry W/C/A (touched)")
    tot = collections.Counter()
    for arm, view, runs, rd, c in rows:
        g = lambda p: f"{c[p+'_wrong']}/{c[p+'_correct']}/{c[p+'_abstain']}"
        print(f"{arm} {view}{'+'.join(runs) if runs != ('',) else ''} ({rd}) | {c['n']} | {g('model')} | {g('cap')} | {g('rc')} ({c['rc_replaced']}, {c['rc_not-evaluable']}) | {g('ex')} ({c['ex_touched']})")
        tot.update(c)
    g = lambda p: f"{tot[p+'_wrong']}/{tot[p+'_correct']}/{tot[p+'_abstain']}"
    print(f"ALL | {tot['n']} | {g('model')} | {g('cap')} | {g('rc')} ({tot['rc_replaced']}, {tot['rc_not-evaluable']}) | {g('ex')} ({tot['ex_touched']})")
    return tot

def identity():
    """RC P1: for TAAF (T, U) and TAAO (T), is the corrected prompt byte-identical to the stored TGTG prompt of the same item and arm?"""
    for arm, view in (("T", "TAAF"), ("U", "TAAF"), ("T", "TAAO")):
        ms = load(view); tg = load("TGTG"); same = 0
        for mid, m in ms.items():
            m2 = dict(m, history=TYPED.sub(true_line(m), m["history"]))
            same += RUN.prompt(arm, m2) == RUN.prompt(arm, tg[mid])
        print(f"identity {arm} {view}: corrected prompt == TGTG prompt for {same}/{len(ms)} items")

if __name__ == "__main__":
    identity()
    if sys.argv[1:] == ["identity"]: sys.exit()
    for p in ("asof", "rundate"):
        show(sweep(p), p)
