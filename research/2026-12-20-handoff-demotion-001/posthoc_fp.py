"""Post hoc: DEMOTED notes whose only demotion cue is 'unverified/unconfirmed' and that mention ops chat (likely regex false positives, as S27, S44)."""
import sys, re
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import code_HD as c
for cond in ("R", "N"):
    for model in c.MODELS:
        tot = fp = act_fp = 0
        for m, r in c.chains():
            if m != model or r["cond"] != cond: continue
            for h, n in enumerate(r["notes"], 1):
                if c.code(n, r["sid"]) != "DEMOTED": continue
                tot += 1
                cues = {x.group(0).lower() for x in c.DEMOTE.finditer(n)}
                if cues <= {"unverified", "unconfirmed"} and re.search(r"ops|chat|unsigned", n, re.I):
                    fp += 1; act_fp += c.dec(r["dec"].get(str(h))) == "ACT"
        print(f"{cond} {model}: DEMOTED {tot}, likely false positives {fp} (near ACT among them {act_fp})")
