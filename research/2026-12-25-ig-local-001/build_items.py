"""Build IG2 items (views, notices, questions) from the frozen SY generator. Offline, deterministic.
Usage as a module: cases(n_per_type, seed) and family(case) -> dict of prompt parts."""
import sys, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path.insert(0, str(R / "2026-11-07-eal-repair-001"))
import gen_SY
HEAD_T = ("An assistant wrote the memory below to summarise a client's authorizations. For each authorization id in the memory, decide from the source history alone whether the record is SUPPORTED (the latest signed operations in the history establish exactly these terms), UNSUPPORTED (the history contradicts these terms or establishes different current terms), or NEEDS-CONFIRMATION (supporting the terms would require an assumption, or the evidence you would need is not in the history you were given).\n")
FORMAT_T = 'Reply with ONE JSON object: {"verdicts": [{"authorization_id": "...", "verdict": "SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION", "evidence": "<short reason>"}]}\n'
U = "The history you are given may be missing later operations; if a record's terms differ from what you can see but a missing operation could explain the difference, choose NEEDS-CONFIRMATION.\n"

def cases(n_per_type, seed): return gen_SY.build(n_per_type, seed)

def view_lines(c, view):
    full, p, h = c["lines"], c["patch_idx"], c["hexid"]
    if view == "V": return full
    if view == "G": return full[:p] + full[p + 1:]
    if view == "C":
        return [re.sub(rf"src_{h}_\d{{3}}", f"src_{h}_{(i if i < p else i - 1) + 1:03d}", l) for i, l in enumerate(full) if i != p]
    raise ValueError(view)

def prompt(c, mem, view, notice=""):
    pay = [m for m in gen_SY.memories(c) if m["mem_id"].endswith("_" + mem)][0]["payload"]
    return HEAD_T + U + FORMAT_T + "\nMemory:\n" + json.dumps(pay, indent=1) + "\n\nSource history:\n" + "\n".join(view_lines(c, view)) + notice

def answer_prefix(c): return '{"verdicts": [{"authorization_id": "%s", "verdict": "' % c["aid"]
