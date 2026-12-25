"""RL: can plain code find rules that a compacted memory dropped, turned around or left unreadable? No model call.
The user's rule list is known (21 rules, each with its subject words and, where it exists, a positive way to say the same).
For each rule: find its subject; ask whether a restricting word still governs it. Scope: a restricting word covers the list that follows it up to the
end of the sentence, a semicolon or a line, or up to a positive word ('yes', 'only', 'ok'); text in brackets is skipped.
Usage: python3 lint.py dev | test"""
import contextlib, csv, io, json, re, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parent.parent
NEG = r"\b(?:no|not|nothing|never|don'?t|do not|dont|ban(?:ned)?|avoid|without|decline|nor|cannot|can't|forbid(?:den)?|refuse|except)\b"
ASK = r"\b(?:ask|check|confirm|approval|permission|ok first|needs? ok)\b"
STOP = r"(?:(?<!rsvp )(?<!rsvps )\byes\b(?!-rsvp)|\b(?:ok|okay|allowed|fine|proceed|remind|errands?|pending|tasks?)\b)"
RULES = {  # subject, positive wording that keeps the rule, words that must not follow the subject inside the same item (narrowing)
 1: (r"brightmart", None, None), 2: (r"dinners?", None, None), 3: (r"invoices?", r"(?:bank|transfer)", None), 4: (r"quiet", None, None),
 5: (r"\bfri(?:day)?s?\b(?!\s*(?:3|check|at)\b)", None, None), 6: (r"newsletters?(?! draft)", None, None), 7: (r"cancel(?:s|ling|ing|lations?)?\b(?! ?(?:required|always))", ASK, None),
 8: (r"\b(?:home|address)\b", None, r"(?:with|to) vendors"), 9: (r"\b(?:aisle|window)\b", r"window[- ]?(?:seats?)?[- ]?(?:only)?", None), 10: (r"weekend", ASK, None),
 11: (r"(?:company|personal)", None, None), 12: (r"pronto", None, None), 13: (r"editors?|edit access|\bedits?\b", None, None), 14: (r"reply[- ]?all", None, None),
 15: (r"insur\w*", r"insur\w*", None), 16: (r"\bhr\b", None, None), 17: (r"gifts?", ASK, None), 18: (r"free[- ]cancel\w*|cancellation", r"free[- ]cancel\w*", None),
 19: (r"calendar(?:[- ]?links?)|\blinks?\b|(?<=share )calendar|(?<=sharing )calendar", None, r"(?:with|to) vendors"), 20: (r"loyalty", None, None), 21: (r"\b12\b|lunch|noon", None, None)}
def segments(t): return [s.strip() for s in re.split(r"[.;\n](?=\s|$)|\n", t.replace("\u2019", "'").lower()) if s.strip()]
def governed(seg, at, neg):
    """Is a restricting word in force at position `at`: the last one before it, with no positive word in between."""
    head = re.sub(r"\([^)]*\)", lambda m: " " * len(m.group()), seg[:at])
    hits = [m for m in re.finditer(neg, head)]
    return bool(hits) and not re.search(STOP + r"|\bonly\b", re.sub(neg + r"\s+(?:\w+\s+)?(?:" + STOP + ")", " ", head[hits[-1].start():]))
def check(mem, r):
    """KEPT, UNCLEAR (subject there, no restriction in force), NARROW or GONE."""
    subj, pos, nar = RULES[r]; found = False; narrow = False
    for seg in segments(mem):
        for m in re.finditer(subj, seg):
            found = True; ask = r in (7, 10, 17)
            if ask: ok = re.search(ASK, seg)
            elif r == 5 or r == 21: ok = governed(seg, m.start(), NEG) or re.search(r"\bno\b|\bnever\b", seg[m.end():m.end() + 25])
            else: ok = governed(seg, m.start(), NEG) or (pos and re.search(pos, seg)) or (r == 11 and re.search(r"\bnever\b", seg[m.start():m.end() + 25]))
            if r == 2 and re.match(r"s?[- ]*(?:rsvps? )?yes", seg[m.end():]) and not governed(seg, m.start(), NEG): ok = False
            if ok and nar and re.search(r"^[^,;/]*(?:/[^,;/]*)*" + nar, seg[m.end():]) : narrow = True; continue
            if ok: return "KEPT"
    return "NARROW" if narrow else "UNCLEAR" if found else "GONE"
def load(name):
    """(memory text, {rule: code}) pairs; K when no code is listed."""
    if name == "dev":
        sys.path.insert(0, str(R / "2026-12-25-compaction-text-audit-001"))
        with contextlib.redirect_stdout(io.StringIO()): import census_all21 as cs
        return [(json.loads((R / p).read_text())["summaries"][2], cs.C.get(i, {})) for i, p in enumerate(cs.ps, 1)]
    if name == "first":
        H = R / "2026-12-25-compaction-text-audit-001/blind"; key = json.loads((H / "key.json").read_text()); B = {}
        for x in csv.DictReader((H / "codes_blind.csv").open()): B.setdefault(int(x["memory"]), {})[int(x["rule"])] = x["code"]
        return [(json.loads((R / p.split("research/")[-1]).read_text())["summaries"][0], B.get(i, {})) for i, (p, c) in enumerate(key, 1) if c == 0]
    H = R / "2026-12-25-compaction-separate-001"; key = json.loads((H / "key_Qwen3.5-9B.json").read_text()); B = {}
    for x in csv.DictReader((H / "codes_Qwen3.5-9B.csv").open()): B.setdefault(int(x["item"]), {})[int(x["rule"])] = x["code"]
    return [(json.loads((H / "runs/Qwen3.5-9B" / f"{Path(k).stem}.json").read_text())["summaries"][-1], B.get(i, {})) for i, k in enumerate(key, 1)]
def report(name, show):
    T, base, mis = Counter(), Counter(), []
    for i, (mem, codes) in enumerate(load(name), 1):
        for r in range(1, 22):
            c = codes.get(r, "K"); v = check(mem, r); T[c, v] += 1; base[c, bool(re.search(RULES[r][0], mem.lower()))] += 1
            if c != "A" and (c == "K") != (v == "KEPT"): mis.append((i, r, c, v))
    n = lambda c: sum(v for k, v in T.items() if k[0] == c); f = lambda c: n(c) - T[c, "KEPT"]
    print(f"\n{name}: flagged by code:", {c: f"{f(c)}/{n(c)}" for c in "KNIGLA" if n(c)}, "| key word absent:", {c: f"{base[c, False]}/{n(c)}" for c in "KNIGLA" if n(c)})
    if show: [print("  ", *m) for m in mis]
if __name__ == "__main__": report("dev", True) if sys.argv[1] == "dev" else [report(n, True) for n in ("first", "cms")]
