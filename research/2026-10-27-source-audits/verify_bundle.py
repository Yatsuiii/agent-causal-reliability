"""Verify preserved research evidence; optionally reproduce three read-only audits."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

EXPORTS = {
    "temporal_reference_audit_script_v1": "scripts/temporal_reference_audit.py",
    "temporal_reference_audit_result_v1": "results/temporal_reference_audit.json",
    "prefix_source_availability_audit_script_v1": "scripts/prefix_source_availability_audit.py",
    "prefix_source_availability_audit_result_v1": "results/prefix_source_availability_audit.json",
    "summary_drift_preimage_audit_script_v1": "failed-attempts/summary_drift_preimage_audit_v1.py",
    "selected_shopping_preimage_audit_script_v2": "scripts/selected_shopping_preimage_audit.py",
    "selected_shopping_preimage_audit_result_v2": "results/selected_shopping_preimage_audit.json",
    "research_continuation_receipt_2026_10_27": "CONTINUATION_RECEIPT.json",
}
AUDITS = [
    ("scripts/temporal_reference_audit.py", "results/temporal_reference_audit.json"),
    ("scripts/prefix_source_availability_audit.py", "results/prefix_source_availability_audit.json"),
    ("scripts/selected_shopping_preimage_audit.py", "results/selected_shopping_preimage_audit.json"),
]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(bundle, source_root=None, reproduce=False):
    manifest = read(bundle / "MANIFEST.json")
    actual = {
        p.relative_to(bundle).as_posix()
        for p in bundle.rglob("*")
        if p.is_file() and p != bundle / "MANIFEST.json"
    }
    if actual != set(manifest):
        raise ValueError("Bundle file inventory differs from manifest")
    for name, expected in manifest.items():
        path = (bundle / name).resolve()
        if not path.is_relative_to(bundle) or digest(path) != expected:
            raise ValueError("Bundle hash mismatch: " + name)
    entries = read(bundle / "AUDIT_EXPORT.json")["entries"]
    for key, name in EXPORTS.items():
        path = bundle / name
        value = entries[key]
        exported = path.read_text(encoding="utf-8") if isinstance(value, str) else read(path)
        if exported != value:
            raise ValueError("Export differs from retained state: " + key)
    checked = 0
    if source_root is not None:
        for name, expected in read(bundle / "SOURCE_INPUT_HASHES.json").items():
            path = (source_root / name).resolve()
            if not path.is_relative_to(source_root) or digest(path) != expected:
                raise ValueError("Source input changed or missing: " + name)
            checked += 1
    reproductions = []
    if reproduce:
        if source_root is None:
            raise ValueError("--reproduce requires --source-root")
        environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        for script, receipt in AUDITS:
            result = subprocess.run(
                [sys.executable, "-B", str(bundle / script)],
                cwd=source_root, env=environment, capture_output=True, text=True,
                timeout=120, check=True,
            )
            if json.loads(result.stdout) != read(bundle / receipt):
                raise ValueError("Reproduced receipt differs: " + receipt)
            reproductions.append({"script": script, "receipt_matches": True})
    return {
        "status": "PASS",
        "manifest_files_verified": len(manifest),
        "retained_state_exports_verified": len(EXPORTS),
        "source_inputs_verified": checked,
        "reproductions": reproductions,
        "new_model_calls": 0,
        "research_scope": "preservation and read-only audit reproduction only",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--reproduce", action="store_true")
    args = parser.parse_args()
    source = args.source_root.resolve() if args.source_root else None
    print(json.dumps(verify(Path(__file__).resolve().parent, source, args.reproduce), indent=2))


if __name__ == "__main__":
    main()
