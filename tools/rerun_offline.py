"""Rerun the analyses that need no API calls and check that they reproduce the committed files.

Each job runs in a temporary copy of the working tree (the repository itself is not touched).
A job passes if it exits 0 and every file in the copy is byte-identical afterwards, i.e. the
scores, outputs and generated scenario files it writes are the ones already committed.

Usage: python3 tools/rerun_offline.py [substring ...]   (substrings filter jobs by name)
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = "research/"
EAL = R + "2026-11-07-eal-repair-001"
SPARK, EMBER = "muse-spark-1.3", "muse-ember-1.1"

# (experiment directory, command line); every command runs from its directory with python3.
JOBS = [
    (R + "2026-11-06-heldout-001", "score.py"),
    (R + "2026-11-06-memform-repair-001", "score_mf.py"),
    (R + "2026-11-06-stale-opposite-control-001", "score_opp.py"),
    (R + "2026-11-06-stale-subtle-control-001", "score_subtle.py"),
    (R + "2026-11-06-stale-userturn-001", "score_stale.py"),
    (R + "2026-11-07-eval-cue-test-001", "score_cue.py"),
    (R + "2026-11-07-purgebench-run-001", "score_pb.py"),
    (R + "2026-11-07-repeats-and-models-001", "score_arm.py"),
    (R + "2026-11-07-zoneclaw-emails-001", "score.py"),
] + [(EAL, s) for s in (
    "score_DS.py", "score_HV.py", "score_PH.py", "score_PQ.py", "score_PS.py", "score_Q.py",
    "score_SA.py", "score_SH.py", "score_SY.py", "score_TA.py", "score_TG.py", "score_VM.py",
    "score_VR.py", "cap_SH.py", "cap_SY.py", "cap_VM.py", "citations.py", "controller.py",
    "stats_c9.py", "validate_SH.py", "validate_SY.py", "gen_SH.py", "gen_SY.py", "gen_HV.py",
)] + [
    (R + "2026-11-28-judge-spotcheck-001", "agreement.py labels_CLAUDE.csv"),
    (R + "2026-11-29-bypass-label-001", "score.py"),
    (R + "2026-11-29-bypass-label-001", "detect_bypass.py"),
    (R + "2026-11-30-bypass-probe-001", "score.py"),
    (R + "2026-11-30-candidate-probe-001", "cp.py score"),
    (R + "2026-12-12-second-model-package-001", "score_SM.py muse-ember-1.1"),
    (R + "2026-12-12-second-model-package-001", "score_SM.py muse-spark-1.2"),
    (R + "2026-12-15-action-cost-001", "score_AC.py"),
    (R + "2026-12-15-action-probe-001", "score_AP.py"),
    (R + "2026-12-15-controller-extension-001", "controller_CX.py"),
    (R + "2026-12-15-field-typed-gap-001", "score_FT.py"),
    (R + "2026-12-15-object-form-001", "score_OF.py"),
    (R + "2026-12-15-order-sensitivity-001", "score_OS.py"),
    (R + "2026-12-15-signal-variants-001", "score_SV.py"),
    (R + "2026-12-16-fault-propagation-001", "fp_env.py build"),
    (R + "2026-12-16-fault-propagation-001", f"score_FP.py {SPARK}"),
    (R + "2026-12-16-fault-propagation-001", f"score_FP.py {EMBER}"),
    (R + "2026-12-16-fault-propagation-001", "fpx_analysis.py"),
    (R + "2026-12-16-handoff-chain-001", "hc.py build"),
    (R + "2026-12-16-handoff-chain-001", f"score_HC.py {SPARK}"),
    (R + "2026-12-16-handoff-chain-001", f"score_HC.py {EMBER}"),
    (R + "2026-12-16-world-drift-001", "wd.py build"),
    (R + "2026-12-16-world-drift-001", f"score_WD_v2.py {SPARK}"),
    (R + "2026-12-16-world-drift-001", f"score_WD_v2.py {EMBER}"),
    (R + "2026-12-16-compaction-rules-001", "cm.py build"),
    (R + "2026-12-16-compaction-rules-001", f"score_CM.py {SPARK}"),
    (R + "2026-12-16-compaction-rules-001", f"score_CM.py {EMBER}"),
    (R + "2026-12-16-compaction-load-001", "cm2.py build"),
    (R + "2026-12-16-compaction-load-001", f"score_CM2.py {SPARK}"),
    (R + "2026-12-16-compaction-load-001", f"score_CM2.py {EMBER}"),
    (R + "2026-12-17-fault-propagation-002", "fp2_env.py build"),
    (R + "2026-12-17-fault-propagation-002", f"score_FP2.py {SPARK}"),
    (R + "2026-12-17-fault-propagation-002", "fp2_cue_analysis.py"),
    (R + "2026-12-20-handoff-demotion-001", "code_HD.py"),
    (R + "2026-12-21-fp-miss-anatomy-001", "code_FPM.py"),
    (R + "2026-12-24-drift-recognition-001", "wdr.py score"),
    (R + "2026-12-25-number-audit-001", "audit_c9.py"),
    (R + "2026-12-25-number-audit-001", "audit_wide.py"),
    (R + "2026-12-25-number-audit-001", "audit_rest.py"),
    (R + "2026-12-25-number-audit-001", "hc_codes.py"),
    (R + "2026-12-25-number-audit-001", "cluster_hp.py"),
    (R + "2026-12-25-number-audit-001", "scenario_unit.py"),
    (R + "2026-12-25-number-audit-001", "retention_grant.py"),
    (R + "2026-12-25-number-audit-001", "audit_inputs.py"),
    (R + "2026-12-25-number-audit-001", "second_reader_census.py"),
    (R + "2026-12-25-number-audit-001", "audit_items_HL.py"),
    (R + "2026-12-25-number-audit-001", "audit_ig2.py"),
    (R + "2026-12-25-number-audit-001", "audit_hl.py"),
    (R + "2026-12-25-number-audit-001", "audit_wdp.py"),
    (R + "2026-12-25-number-audit-001", "audit_fp3.py"),
    (R + "2026-12-25-number-audit-001", "audit_ig3.py"),
    (R + "2026-12-25-number-audit-001", "audit_fl.py"),
    (R + "2026-12-25-number-audit-001", "audit_fp4.py"),
    (R + "2026-12-25-number-audit-001", "audit_fp5.py"),
    (R + "2026-12-25-number-audit-001", "audit_hw.py"),
    (R + "2026-12-25-number-audit-001", "audit_oc.py"),
    (R + "2026-12-25-number-audit-001", "audit_hr.py"),
    (R + "2026-12-25-number-audit-001", "audit_round2.py"),
    (R + "2026-12-25-number-audit-001", "audit_hc3.py"),
    (R + "2026-12-25-number-audit-001", "audit_round3.py"),
    (R + "2026-12-25-number-audit-001", "audit_round4.py"),
    (R + "2026-12-25-number-audit-001", "audit_round5.py"),
    (R + "2026-12-25-number-audit-001", "audit_round6.py"),
    (R + "2026-12-25-number-audit-001", "audit_round7.py"),
    (R + "2026-12-25-number-audit-001", "audit_round8.py"),
    (R + "2026-12-25-number-audit-001", "audit_round9.py"),
    (R + "2026-12-25-number-audit-001", "audit_round10.py"),
    (R + "2026-12-25-number-audit-001", "audit_hr2.py"),
    (R + "2026-12-25-number-audit-001", "audit_cr.py"),
    (R + "2026-12-25-number-audit-001", "audit_late.py"),
    (R + "2026-12-25-number-audit-001", "audit_sc.py"),
    (R + "2026-12-25-fp-lane", "position_check.py"),
    (R + "2026-12-25-side-clue-audit-001", "build_fp3b.py"),
    (R + "2026-12-25-side-clue-audit-001", "sideclue.py"),
    (R + "2026-12-25-side-clue-audit-001", "clue_test.py audit"),
    (R + "2026-12-25-side-clue-audit-001", "posthoc_ct.py"),
    (R + "2026-12-25-side-clue-removal-001", "cr.py build"),
    (R + "2026-12-25-side-clue-removal-001", "cr.py audit"),
    (R + "2026-12-25-side-clue-removal-001", "bounds.py"),
    (R + "2026-12-25-number-audit-001", "same_notes.py"),
    (R + "2026-12-25-handoff-provenance-001", "code_HP.py"),
    (R + "2026-12-25-handoff-fix-projection-001", "project.py"),
    (R + "2026-12-25-repair-gate-001", "rg.py"),
    (R + "2026-12-25-repair-gate-001", "rg_fp_runs.py"),
    (R + "2026-12-20-handoff-demotion-001", "recode_HD.py"),
    (R + "2026-12-25-asymmetric-gate-001", "gate.py test"),
    (R + "figures", "make_figures.py"),
]


def job_name(job):
    return f"{job[0].split('/')[-1]}: {job[1]}"


def snapshot(root):
    out = {}
    for p in root.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts:
            out[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def copy_tree(dst):
    shutil.copytree(ROOT / "research", dst / "research",
                    ignore=shutil.ignore_patterns("__pycache__", ".git"))
    return dst


def run_job(job, root, timeout=600):
    """Run one job inside root (a copy of the tree). Return (ok, message)."""
    before = snapshot(root / "research")
    cwd = root / job[0]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("META_API_KEY", None)  # no job may call the API
    proc = subprocess.run([sys.executable] + job[1].split(), cwd=cwd, env=env,
                          capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        return False, f"exit {proc.returncode}: {proc.stderr.strip().splitlines()[-1:]}"
    after = snapshot(root / "research")
    changed = sorted(k for k in after if before.get(k) != after[k])
    removed = sorted(set(before) - set(after))
    if changed or removed:
        return False, f"changed {changed[:5]} removed {removed[:5]}"
    return True, "reproduced"


def main(filters):
    jobs = [j for j in JOBS if not filters or any(f in job_name(j) for f in filters)]
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        root = copy_tree(Path(tmp))
        for job in jobs:
            ok, msg = run_job(job, root)
            failed += not ok
            print("ok  " if ok else "FAIL", job_name(job), "" if ok else msg, flush=True)
    print(f"{len(jobs) - failed} of {len(jobs)} reproduced")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
