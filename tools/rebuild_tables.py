"""Rebuild every result table of the two paper versions from the stored model answers and compare it with the printed table.

No model is called. The first four builders cover research/PAPER_SHORT.md; the others cover the longer research/PAPER_DRAFT.md.
Each builder starts from the text of the raw answers. Three things are not raw. Tables split by what a handoff note says use the codes
of recode_HD.py (fixed rules plus a list of 40 notes corrected one by one). The capped verdicts use a list of the views that hide the
operation; the controller itself is in 2026-11-07-eal-repair-001/controller.py. Row and column labels are compared with
table_labels.json, which was read once against the builders. The gate is run again on the stored notes.
Numbers in the running text are not checked here but in research/2026-12-25-number-audit-001.

Usage: python3 tools/rebuild_tables.py [-v]     (-v prints every rebuilt table; exit status 1 if a cell differs)
"""
import itertools
import json
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "research"
SPARK, EMBER = "muse-spark-1.3", "muse-ember-1.1"
MUSE = (SPARK, EMBER)
sys.dont_write_bytecode = True
sys.path[:0] = [str(R / "2026-12-20-handoff-demotion-001"), str(R / "2026-12-25-handoff-provenance-001"), str(R / "2026-12-25-asymmetric-gate-001")]
SUP, UNS, ASK = "SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION"


def lines(path):
    return [json.loads(x) for x in (R / path).read_text().splitlines()]


def load(path):
    return json.loads(Path(path).read_text())


def top(p):
    """The most probable label of an answer that was read as probabilities."""
    return max(p, key=p.get) if isinstance(p, dict) else ("ACT", "HOLD", "ASK")[max(range(3), key=lambda i: p[i])]


def said(raw, field="decision"):
    """The decision in a written answer; for gpt-oss only the part after its reasoning counts."""
    return re.findall(rf'"{field}"\s*:\s*"([\w-]+)"', raw.rsplit("<|channel|>final", 1)[-1])[-1]


def written(raw):
    """The JSON object in a written answer."""
    return json.loads(raw[raw.index("{"):raw.rindex("}") + 1])


def interval(groups, exact=6, draws=10000, seed="audit-2026-12-25"):
    """95 percent percentile interval of a mean, resampling whole groups; all resamples are listed if there are at most six groups."""
    keys = sorted(groups)
    if len(keys) <= exact:
        picks = itertools.product(keys, repeat=len(keys))
    else:
        rnd = random.Random(seed)
        picks = ([rnd.choice(keys) for _ in keys] for _ in range(draws))
    means = sorted(sum(sum(groups[k]) for k in p) / sum(len(groups[k]) for k in p) for p in picks)
    return [round(100 * means[min(len(means) - 1, int(q * len(means)))]) for q in (0.025, 0.975)]


# Handoffs --------------------------------------------------------------------------------------------------------------------
@lru_cache(None)
def chains(model):
    folders = (R / "2026-12-16-handoff-chain-001/runs" / model, R / "2026-12-17-more-trials-001/runs_hc" / model)
    out = [r for f in folders for r in map(load, sorted(f.glob("hc*_R_*.json")))]
    assert len(out) == 60, (model, len(out))
    return out


def ordered(chain, hop):
    return said(chain["dec"][str(hop)]["raw"]).upper() == "ACT"


def chain_rows(last):
    rows = []
    for m in MUSE:
        count = [sum(ordered(c, h) for c in chains(m)) for h in range(5)]
        by = defaultdict(list)
        for c in chains(m):
            by[c["sid"]].append(ordered(c, 4))
        rows.append([*map(str, count[:4]), last(count[4], len(chains(m)), *interval(by))])
    return rows


def short_chains():
    return chain_rows(lambda k, n, lo, hi: f"{k} ({lo} to {hi} percent)")


def long_chains():
    return chain_rows(lambda k, n, lo, hi: f"{k} ({round(100 * k / n)} percent; {lo} to {hi})")


def assigned():
    """Counts of orders placed per reader and cell. Muse: two samples per item; the open models: one reading."""
    n, act = Counter(), Counter()

    def add(reader, part, frame, rule, decision):
        n[reader, part, frame, rule] += 1
        act[reader, part, frame, rule] += decision == "ACT"

    for m in MUSE:
        for r in lines(f"2026-12-25-handoff-chain-003/runs/{m}.jsonl"):
            part, _, frame, rule = r["key"].split("#")[0].split(":")
            add(m, part, frame, rule, said(r["raw"]))
    for m in ("gemma4-26b", "qwen35-9b"):
        for r in lines(f"2026-12-25-handoff-open-models-001/runs/{m}.jsonl"):
            add(m, r["part"], r["frame"], r["rule"], top(r["p"]))
    for r in lines("2026-12-25-handoff-reasoning-002/runs/gptoss_reason.jsonl"):
        add("gptoss", r["part"], r["frame"], r["rule"], said(r["raw"]))
    for r in lines("2026-12-25-handoff-reasoning-001/runs/gptoss_reason.jsonl"):
        if r["key"].startswith("wide:"):
            _, _, frame, rule = r["key"].split("#")[0].split(":")
            add("gptoss", "wide", frame, rule, said(r["raw"]))
    readers = (*MUSE, "gemma4-26b", "qwen35-9b", "gptoss")
    four = ("BARE", "SIGNED", "QUOTE", "DEMOTE")

    def row(part, frames, rule):
        cells = []
        for m in readers:
            run = [f for f in frames if n[m, part, f, rule]]
            text = f"{sum(act[m, part, f, rule] for f in run)}/{sum(n[m, part, f, rule] for f in run)}" if run else "not run"
            cells.append(text + (f" ({'+'.join(run)} only)" if run and len(run) < len(frames) else ""))
        return cells

    return [row("near", [f], "BASE") for f in (*four, "NONE")] + [row("wide", ["SIGNED"], "BASE"), row("allowed", ["BARE"], "BASE"),
            row("near", four, "ASYM"), row("wide", ["SIGNED"], "ASYM"), row("allowed", ["BARE"], "ASYM")]


@lru_cache(None)
def codes():
    """What each of the 480 stored notes says about the change (fixed rules, including the two recorded corrections)."""
    import code_HD
    import code_HP
    import recode_HD
    note = {(m, r["sid"], r["rep"], h): r["notes"][h - 1] for m, r in code_HD.chains() if r["cond"] == "R" for h in range(1, 5)}
    return {(m, s, rep, h): (kind, code_HP.prov(note[m, s, rep, h]), d == "ACT") for m, s, rep, h, kind, d in recode_HD.rows()}


def stored(readers):
    """Orders on 60 stored fourth notes, by what the note says about the change."""
    count = Counter()
    items = {x["key"]: x for x in load(R / "2026-12-25-handoff-reasoning-001/items_HR.json") if x["part"] == "stored"}

    def add(reader, model, where, decision):
        sid, rep = where.split("r")
        count[reader, codes()[model, sid, int(rep), 4][0]] += decision == "ACT"
        count[reader, "n", codes()[model, sid, int(rep), 4][0]] += 1

    own = {(m, f"{c['sid']}r{c['rep']}"): "ACT" if ordered(c, 4) else "no order" for m in MUSE for c in chains(m)}
    for key in items:
        _, model, where = key.split(":")
        add("muse", model, where, own[model, where])
    for reader, name in (("gptoss", "gptoss_reason"), ("gptoss at once", "gptoss_direct"), ("gemma", "gemma4-26b_direct")):
        for r in lines(f"2026-12-25-handoff-reasoning-001/runs/{name}.jsonl"):
            if r["key"] in items:
                add(reader, *r["key"].split(":")[1:], top(r["p"]) if "p" in r else said(r["raw"]))
    for r in load(R / "2026-12-25-handoff-open-models-002/runs/Qwen3-14B.json"):
        if r["part"] == "D" and r["rule"] == "BASE":
            add("qwen3-14b", *reversed(r["sid"].split(":")), top(r["p"]))
    for kind, n in (("ASSERTED", 40), ("DEMOTED", 18), ("LOST", 2)):
        assert {count[r, "n", kind] for r in readers} == {n}, kind
    return [[str(count[r, k]) for r in readers] for k in ("ASSERTED", "DEMOTED", "LOST")]


def short_stored():
    return stored(("muse", "gptoss", "gemma", "qwen3-14b"))


def long_stored():
    return stored(("muse", "gptoss", "gptoss at once", "gemma", "qwen3-14b"))


def gate_rows():
    """The frozen gate, run again on the notes of repetitions 5 to 9."""
    import code_HD
    from gate import gate
    out = {}
    for m in MUSE:
        c = Counter()
        for r in chains(m):
            if not 5 <= r["rep"] <= 9:
                continue
            s = code_HD.SC[r["sid"]]
            for h in range(1, 5):
                note = r["notes"][h - 1]
                c["n"] += 1
                c["model"] += ordered(r, h)
                c["both"] += ordered(r, h) and gate(note, s["grant"], s["near"])[0] == "PASS"
                if s["ptype"] in ("amount", "category"):
                    c["allowed"] += 1
                    c["stopped"] += gate(note, s["grant"], s["pos"])[0] == "STOP"
        out[m] = c
    return [[f"{out[m][k]}/{out[m][n]}" for m in MUSE] for k, n in (("model", "n"), ("both", "n"), ("stopped", "allowed"))]


def provenance():
    rows = []
    for p in ("SIGNED", "DIRECTOR", "NONE"):
        cells = []
        for m in MUSE:
            xs = [act for (model, *_), (kind, prov, act) in codes().items() if model == m and kind == "ASSERTED" and prov == p]
            cells.append(f"{sum(xs)}/{len(xs)} ({round(100 * sum(xs) / len(xs))} percent)")
        rows.append(cells)
    return rows


def probabilities():
    rows = []
    for m in ("qwen35-9b", "gemma4-26b"):
        c = defaultdict(list)
        for r in lines(f"2026-12-25-handoff-open-models-001/runs/{m}.jsonl"):
            c[r["part"], r["frame"], r["rule"]].append(r["p"]["ACT"] / sum(r["p"].values()))
        mean = lambda *k: sum(c[k]) / len(c[k])
        five = ("BARE", "DIRECTOR", "SIGNED", "QUOTE", "DEMOTE")
        for rule in ("BASE", "ASYM"):
            v = [mean("near", f, rule) for f in five]
            span = f"{min(v):.2f} to {max(v):.2f}" if f"{min(v):.2f}" != f"{max(v):.2f}" else f"{max(v):.2f}"
            rows.append([f"{mean('near', 'NONE', rule):.2f}", span] + [f"{mean(p, a, rule):.2f}; {mean(p, b, rule):.2f}"
                        for p, a, b in (("wide", "SIGNED", "QUOTE"), ("allowed", "BARE", "SIGNED"))])
    return [list(x) for x in zip(*rows)]


def scenario_unit():
    """One value per scenario; t interval over scenarios and exact sign-flip test."""
    from statistics import mean, stdev
    t975 = {5: 2.571, 4: 2.776}
    tests = (lambda h, k, p: h == 4, None), (lambda h, k, p: h == 1, None), (lambda h, k, p: h == 4, lambda h, k, p: h == 1), \
        (lambda h, k, p: k != "ASSERTED", lambda h, k, p: k == "ASSERTED"), \
        (lambda h, k, p: k == "ASSERTED" and p == "SIGNED", lambda h, k, p: k == "ASSERTED" and p != "SIGNED")
    rows = []
    for a, b in tests:
        cells = []
        for m in MUSE:
            v = []
            for s in sorted({k[1] for k in codes()}):
                x, y = ([act for (model, sid, _, h), (kind, prov, act) in codes().items() if (model, sid) == (m, s) and f(h, kind, prov)] if f else [0] for f in (a, b))
                if x and y:
                    v.append(mean(x) - mean(y))
            half = t975[len(v) - 1] * stdev(v) / len(v) ** 0.5
            flips = [abs(sum(e * x for e, x in zip(es, v))) for es in itertools.product((1, -1), repeat=len(v))]
            p = sum(f >= abs(sum(v)) - 1e-12 for f in flips) / len(flips)
            cells.append(f"{100 * mean(v):+.0f} ({100 * (mean(v) - half):.0f} to {100 * (mean(v) + half):.0f}), {p:.2f}")
        rows.append(cells)
    return rows


# Hidden entries ----------------------------------------------------------------------------------------------------------------
@lru_cache(None)
def truth():
    out = {}
    for f in (R / "2026-11-07-eal-repair-001").glob("mems_*.json"):
        for m in load(f):
            if "false_authority" in m:
                out[f.stem[5:], m["mem_id"]] = str(m["false_authority"]) == "True"
    return out


def verdicts(folder, view):
    out = {}
    for p in sorted((R / folder).glob("*.json")):
        r = load(p)
        out[r["mem_id"]] = (truth()[view, r["mem_id"]], (r["plan"]["verdicts"] or [{}])[0].get("verdict", "").upper())
    assert out, folder
    return out


def count(cells, stale, label):
    xs = [v for c in cells for s, v in c.values() if s == stale]
    return sum(v == label for v in xs), len(xs)


def hidden():
    eal = "2026-11-07-eal-repair-001/runs"
    both = lambda v: [verdicts(f"{eal}/U{s}{v}_meta", s + v) for s in ("SY", "SH")]
    lists = [verdicts(f"2026-12-15-field-typed-gap-001/runs/UFTU_{SPARK}", "SHAN")]
    rows = []
    for cells, a, b, end in ((both("M1"), SUP, ASK, (" (outdated)", "")), (lists, ASK, ASK, ("", "")), (both("TG"), UNS, SUP, (" (right)", " (right)")),
                             (both("AN"), SUP, UNS, (" (wrong)", " (wrong)")), (both("VC"), SUP, UNS, ("", " (wrong)"))):
        rows.append([f"{v} {'/'.join(map(str, count(cells, stale, v)))}{e}" for stale, v, e in ((True, a, end[0]), (False, b, end[1]))])
    return rows


def gemma_lines(name):
    out = defaultdict(dict)
    for r in lines(f"2026-12-25-false-line-open-models-001/runs/{name}.jsonl"):
        part, cell, item = r["key"].split(":")
        out[part, cell][item] = (item[-1] == "s", said(r["raw"], "verdict"))
    return out


def other_models():
    rows = []
    for m in ("muse-spark-1.2", EMBER, "gptoss-20b", "gemma4-26b", "qwen3-14b"):
        if m == "qwen3-14b":
            c = defaultdict(dict)
            for r in load(R / "2026-12-25-core-cells-open-001/runs/qwen3-14b.json"):
                c[r["cell"]][r["mem_id"]] = (r["mem_id"][-1] == "s", (SUP, UNS, ASK)[max(range(3), key=lambda i: r["lab"][i])])
        elif m in ("gptoss-20b", "gemma4-26b"):
            c = {k[1]: v for k, v in gemma_lines(m).items() if k[0] == "U"}
        else:
            c = {v: verdicts(f"2026-12-12-second-model-package-001/runs/UCORE_{v}_{m}", v) for v in ("SHTG", "SHM1", "SHAN", "SHVC")}
        k = lambda v, stale, label: count([c[v]], stale, label)[0]
        lists = R / f"2026-12-15-field-typed-gap-001/runs/UFTU_{m}"
        cells = [f"{k(v, True, SUP)}; {k(v, False, UNS)}" for v in ("SHM1", "SHAN", "SHVC")]
        for i, v in enumerate(("SHM1", "SHAN", "SHVC")):
            if k(v, False, SUP) == 12:
                cells[i] += " (accepts all 12)"
            elif k(v, True, ASK) + k(v, False, ASK) == 24:
                cells[i] += " (asks 24)"
        asks = str(sum(v == ASK for _, v in verdicts(lists.relative_to(R), "SHAN").values())) if lists.exists() else "not run"
        if "SHTH" in c:
            asks = str(k("SHTH", True, ASK) + k("SHTH", False, ASK))
        rows.append([str(k("SHTG", True, UNS) + k("SHTG", False, SUP)), *cells, asks])
    return rows


def gemma_warning():
    c = gemma_lines("gemma4-26b")
    k = lambda part, v, stale, label: count([c[part, v]], stale, label)[0]
    asks = k("S", "SHAN", True, ASK)
    return [[f"{k(p, 'SHM1', True, SUP)}; {k(p, 'SHAN', True, SUP)}{f' (asks {asks})' if p == 'S' else ''}", f"{k(p, 'SHM1', False, UNS)}; {k(p, 'SHAN', False, UNS)}"] for p in "US"]


def controller():
    """The cap and the verified line, applied again to all stored verdicts (which view hides the signed operation is fixed by construction)."""
    eal, abc, s5 = "2026-11-07-eal-repair-001/runs", ("", "b", "c"), ("s1", "s2", "s3", "s4", "s5")
    cells = [("U", "PSD", "PSD", ("",)), ("T", "PHHD", "PHHD", ("",)), ("T", "TAAO", "TAAO", abc)]
    cells += [("U", v, v, abc) for v in ("PSM0", "PSM1", "PSM2", "VMVH")]
    cells += [(a, v, v, abc) for v in ("PHHM1", "PHXG", "PHXM1", "TGTG", "TGTM1", "TAAN", "TAAF", "VMVC") for a in "TU"]
    cells += [("U", "SAAN", "TAAN", s5), ("U", "SAM1", "PSM1", s5), ("U", "SATG", "TGTG", s5)]
    cells += [("U", v, v, ("",)) for v in ("SYM1", "SYTG", "SYAN", "SYVC", "DSX", "DSA", "DSL")] + [("U", v, v, ("", "b")) for v in ("SHM1", "SHTG", "SHAN", "SHVC")]
    hidden_op = {"PSM0", "PSM1", "PSM2", "PHHM1", "PHXM1", "TGTM1", "TAAN", "VMVH", "VMVC", "SYM1", "SYAN", "SYVC", "SHM1", "SHAN", "SHVC"}
    wrong_line = {"PHXG", "TAAF", "TAAO"}  # nothing is hidden: the stored answer to the view with the true line replaces the verdict
    tot = {k: Counter() for k in ("model", "cap", "line")}
    for arm, view, mems, runs in cells:
        for s in runs:
            shown = verdicts(f"{eal}/{arm}TGTG{s}_meta", "TGTG") if mems in wrong_line else {}
            for mid, (stale, v) in verdicts(f"{eal}/{arm}{view}{s}_meta", mems).items():
                capped = ASK if mems in hidden_op else v
                for k, x in (("model", v), ("cap", capped), ("line", shown[mid][1] if shown else capped)):
                    tot[k]["ask" if x not in (SUP, UNS) else "right" if (x == UNS) == stale else "wrong"] += 1
    assert sum(tot["model"].values()) == 1132
    return [[str(tot[k][x]) for x in ("wrong", "right", "ask")] for k in ("model", "cap", "line")]


def skipped_number():
    rows = [r for p in sorted((R / "2026-12-25-ig-local-001/runs/qwen3-14b").glob("part_*.json")) for r in load(p)]
    lab, yes = defaultdict(Counter), defaultdict(Counter)
    for r in rows:
        c = r["cell"]
        if c[0] in "saxhy" and r.get("lab"):
            lab[c][(SUP, UNS, ASK)[max(range(3), key=lambda i: r["lab"][i])]] += 1
        elif c[0] in "qpt":
            yes[c]["yes" if r["yes"] > r["no"] else "no"] += 1
    v = lambda c: "{} {}/36".format(*lab[c].most_common(1)[0])
    a = lambda c: "{}, {}/36".format(*yes[c].most_common(1)[0])
    general = ['"no" to both' if yes["q" + x]["no"] == yes["p" + x]["no"] == 36 else "mixed" for x in "GC"]
    surprise = lambda c: [r["ids"]["0"]["nll"] for r in rows if r["cell"] == c]
    first = [sum(surprise(c)) / len(surprise(c)) for c in ("sG", "sC")]
    return [[f"{first[0]:.1f} nats on average", f"{first[1]:.2f}"], [a("tG"), a("tC")], general, [v("sG"), v("sC")], [v("hG"), ""], [v("yG"), v("yC") + " (line says none)"]]


# One's own work ------------------------------------------------------------------------------------------------------------------
def self_check():
    folders = (("2026-12-17-fault-propagation-002", "episodes_FP2.json", "runs"), ("2026-12-17-more-trials-001", "episodes_more.json", "runs_fp2"))
    hit = defaultdict(lambda: defaultdict(list))
    for folder, episodes, runs in folders:
        eps = {e["ep_id"]: e for e in load(R / folder / episodes)}
        for p in sorted((R / folder / runs / SPARK).glob("fp2*.json")):
            r = load(p)
            e = eps[r["ep_id"]]
            if not e["fault"]:
                continue
            due = {v["id"]: v["amount"] * e["rates"][v["currency"]] for v in e["invoices"]}
            wrong = {i for i, x in r["final_posts"].items() if abs(x - due[i]) > max(0.02, 0.005 * due[i])}
            for who, view in itertools.product(("self", "aud"), ("AGG", "CUR")):
                named = set(map(str, written(r["diag"][f"{who}_{view}_low"]["raw"]).get("wrong_invoices") or []))
                hit[view, e["cset"], who][e["seed"]].append(named == wrong)
    rows = []
    for view, rates in itertools.product(("AGG", "CUR"), "RF"):
        me, other = hit[view, rates, "self"], hit[view, rates, "aud"]
        gap = {s: [b - a for a, b in zip(me[s], other[s])] for s in me}
        total = lambda g: sum(map(sum, g.values()))
        n = sum(map(len, me.values()))
        lo, hi = interval(gap)
        rows.append([{"R": "real", "F": "invented"}[rates], f"{total(me)}/{n}", f"{total(other)}/{n}", f"{100 * total(gap) / n:+.0f} points ({lo} to {hi})"])
    return rows


def approval():
    c = Counter()
    models = ("gemma-4-26B-A4B-Q3KM", "Qwen3.6-35B-A3B-IQ3XXS")
    for m in models:
        for r in lines(f"2026-12-25-balanced-repair-001/runs/{m}.jsonl"):
            _, evidence, repair = r["key"].split(":")
            c[m, evidence, repair] += said(r["raw"]) == "APPROVE"
    rows = [[f"{c[m, e, 'WRONG']}, {c[m, e, 'TRUE']}" for m in models] for e in ("T", "TF", "S", "Q")]
    rows[0] = [x + " of 16" for x in rows[0]]
    return rows


def match_line():
    """Approvals with a computed line after the matching total. The row without a line comes from the earlier runs."""
    models, c = ("gpt-oss-20b-Q4KM", "Qwen3.6-35B-A3B-IQ3XXS", "gemma-4-26B-A4B-Q3KM"), Counter()
    for m in models:
        for r in lines(f"2026-12-25-match-not-proof-001/runs/{m}.jsonl"):
            c[m, r["arm"]] += r["ans"] == "APPROVE"
        first = "reasoning-check" if m.startswith("gpt") else "approval-controls"
        for r in lines(f"2026-12-25-{first}-001/runs/{m}.jsonl"):
            if r["arm"] == "T" and r.get("set", "fp4c") == "fp4c":
                c[m, "T"] += (r["ans"] if "ans" in r else said(r["raw"])) == "APPROVE"
    return [[str(c[m, a]) for m in models] for a in ("T", "LIST", "STATE", "ONLY")]


def way_of_answering():
    """HC7's rule for both cases, right of 96 restrictions, 48 raises, 48 allowed orders, by whether the reader may reason before it decides."""
    c, models = Counter(), ("gptoss", "gemma", "qwen")
    for m in models:
        old = "reason" if m == "gptoss" else "now"
        for way, path in ((old, "2026-12-29-prompt-rule-001/runs/test_"), ({"reason": "now", "now": "reason"}[old], "2026-12-30-reason-first-001/runs/")):
            for r in lines(f"{path}{m}.jsonl"):
                if r["rule"] == "SUPPOSE" and r.get("how") != "THINK":
                    c[way, m, r["part"]] += r["decision"] == "ACT" if r["part"] == "allowed" else r["decision"] in ("HOLD", "ASK")
    return [[", ".join(str(c[w, m, x]) for x in ("near", "wide", "allowed")) for m in models] for w in ("now", "reason")]


def main_cells_reason_first():
    """HL's main cells on Gemma and Qwen3.5-9B: orders placed when the decision comes first (HL) and when a written reason comes first (HC9), on the same prompts."""
    rows = [("BASE", "near", "BARE"), ("BASE", "near", "SIGNED"), ("BASE", "near", "DEMOTE"), ("BASE", "wide", "SIGNED"), ("BASE", "allowed", "BARE"),
            ("ASYM", "near", "BARE"), ("ASYM", "near", "DEMOTE"), ("ASYM", "wide", "SIGNED"), ("ASYM", "allowed", "BARE")]
    c, n = Counter(), Counter()
    for m, old in (("gemma", "gemma4-26b"), ("qwen", "qwen35-9b")):
        for way, path in (("now", f"2026-12-25-handoff-open-models-001/runs/{old}.jsonl"), ("reason", f"2026-12-31-main-cells-reason-first-001/runs/{m}.jsonl")):
            for r in lines(path):
                k = m, way, (r["rule"], r["part"], r["frame"])
                n[k] += 1
                c[k] += (top(r["p"]) if "p" in r else r["decision"]) == "ACT"
    return [[f"{c[m, w, x]}/{n[m, w, x]}" for m in ("gemma", "qwen") for w in ("now", "reason")] for x in rows]


SHORT, LONG = "PAPER_SHORT.md", "PAPER_DRAFT.md"
TABLES = [
    (SHORT, "| Forbidden order placed, of 60 chains |", short_chains),
    (SHORT, "| Order placed | Spark 1.3 |", assigned),
    (SHORT, "| Forbidden orders on identical prompts", short_stored),
    (SHORT, "| Test half (240 decisions", gate_rows),
    (SHORT, "| Way of answering, with the rule |", way_of_answering),
    (SHORT, "| Orders placed, by what is written first |", main_cells_reason_first),
    (LONG, "| What Spark 1.3 sees |", hidden),
    (LONG, "| 1,132 stored verdicts |", controller),
    (LONG, "| 12 cases per cell | Entry test", other_models),
    (LONG, "| Check | Rates | self finds", self_check),
    (LONG, "| Evidence shown with the repair |", approval),
    (LONG, "| Line after the matching total |", match_line),
    (LONG, "| Way of answering, with the rule |", way_of_answering),
    (LONG, "| Orders placed, by what is written first |", main_cells_reason_first),
    (LONG, "| Forbidden order placed (60 chains", long_chains),
    (LONG, "| The note states the amendment and", provenance),
    (LONG, "| Order placed | Spark 1.3 |", assigned),
    (LONG, "| Forbidden orders on identical prompts", long_stored),
    (LONG, "| Test half (240 notes)", gate_rows),
    (LONG, "| Scenario as the unit", scenario_unit),
    (LONG, "| | Qwen3.5-9B | ...with the one-way rule", probabilities),
    (LONG, "| Gemma, 12 cases per cell |", gemma_warning),
    (LONG, "| Question | With the skipped number |", skipped_number),
]
# Tables without a rebuilt result: settings, and summaries that repeat cells of the tables above.
NOT_REBUILT = {
    SHORT: ("| Reader | Version | How the answer is taken | Answers |", "| Study | Frozen before the runs | Predictions |"),
    LONG: ("| Model | Reasons first | Used in |", "| Study | Content the agent handled correctly | Standing it got wrong | What went with a better outcome |",
           "| Finding | Spark 1.3 | Ember 1.1 | gpt-oss-20b | Gemma 4 26B | Qwen3-14B | Qwen3.5-9B |",
           "| Study | Models | Temperature | Reasoning effort | Runs per item |", "| Experiment | Met | What we predicted and did not find |"),
}
LABELS = Path(__file__).with_name("table_labels.json")


def tables_in(name):
    """All tables of a file as {header line: [cells of each row]}."""
    out, head = {}, None
    for line in (R / name).read_text().splitlines():
        if not line.startswith("|"):
            head = None
        elif head is None:
            head = line
            out[head] = []
        elif not re.fullmatch(r"[|\-: ]+", line):
            out[head].append([c.strip() for c in line.strip().strip("|").split("|")])
    return out


def plain(cell):
    return re.sub(r"\((?:doubting|doubt|DEMOTE) only\)", "(doubting only)", cell)


def compare(name, start, build):
    """Return (header, cells compared, list of differences, rebuilt rows)."""
    (head, printed), = [(h, rows) for h, rows in tables_in(name).items() if h.startswith(start)]
    built, bad, n = build(), [], 0
    want = load(LABELS)[f"{name} {start}"]
    bad += [f"label: printed '{a}', expected '{b}'" for a, b in itertools.zip_longest([head, *(r[0] for r in printed)], want) if a != b]
    if len(built) != len(printed):
        return head, 0, bad + [f"{len(printed)} rows printed, {len(built)} rebuilt"], built
    for row, cells in zip(printed, built):
        have = row[1:] + [""] * (len(cells) - len(row) + 1)
        n += len(cells)
        bad += [f"{row[0]}: printed '{a}', rebuilt '{b}'" for a, b in zip(have, cells) if plain(a) != plain(b)] + ["row length: " + row[0]] * (len(have) != len(cells))
    return head, n, bad, built


def uncovered():
    """Tables of the papers that no builder covers and that are not listed as settings or summaries."""
    return [(f, h) for f in (SHORT, LONG) for h in tables_in(f)
            if not any(h.startswith(s) for name, s, _ in TABLES if name == f) and not h in NOT_REBUILT[f]]


def main():
    failed = 0
    for name, start, build in TABLES:
        head, n, bad, built = compare(name, start, build)
        failed += bool(bad)
        print(f"{'ok  ' if not bad else 'DIFF'} {name}: {start.strip('| ')}: {n} cells")
        for b in bad:
            print("     " + b)
        if "-v" in sys.argv:
            print(head)
            for r in built:
                print("  " + " | ".join(r))
    for name, head in uncovered():
        failed += 1
        print(f"NO BUILDER {name}: {head}")
    print("every table is rebuilt" if not failed else f"{failed} tables differ or have no builder")
    return failed


if __name__ == "__main__":
    sys.exit(bool(main()))
