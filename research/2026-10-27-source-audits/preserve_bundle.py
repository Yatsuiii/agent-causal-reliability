"""One-shot export, input verification, reproduction and sealing of the recovery bundle."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

bundle = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("verify_bundle", bundle / "verify_bundle.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)
payload = checker.read(bundle / "AUDIT_EXPORT.json")
entries = payload["entries"]
source = Path(payload["source_project"])
os.chmod(bundle, 0o700)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    with path.open("x", encoding="utf-8") as stream:
        stream.write(data)
    os.chmod(path, 0o600)


for key, name in checker.EXPORTS.items():
    save(bundle / name, entries[key])
save(bundle / "failed-attempts/FAILURE.json", {
    "status": "FAILED_AUDIT_ATTEMPT_NOT_SCIENTIFIC_RESULT",
    "observed_exit_code": 1,
    "observed_exception": "AssertionError",
    "observed_script_line": 17,
    "cause": "Three shopping cases incorrectly grouped as summary_drift before exact source matching.",
    "correction": "Successful v2 matches all six shopping actors to exact source families.",
    "raw_terminal_log_available": False,
    "record_origin": "Reconstructed failure metadata from observed tool result; script bytes exported exactly.",
})
frozen = checker.read(source / "data/derived/017-source-review-rubric/freeze-002/FREEZE.json")["sha256"]
inputs = dict(frozen)
relative = "data/derived/017-source-review-rubric/freeze-002/FREEZE.json"
inputs[relative] = checker.digest(source / relative)
relative = "experiments/017-source-review-rubric/review_contract.py"
last_seal = checker.read(source / "data/derived/017-source-review-rubric/chat-framing-001/ARTIFACT_HASHES.json")
assert checker.digest(source / relative) == last_seal[relative]
inputs[relative] = last_seal[relative]
for row in entries["selected_shopping_preimage_audit_result_v2"]["source_pins"].values():
    inputs[row["path"]] = row["sha256"]
for name, expected in entries["temporal_reference_audit_result_v1"]["source_bytes_match_pinned_git_blobs"].items():
    inputs["external/reading-010-memory-rollback/" + name] = expected
relative = "data/derived/017-source-review-rubric/ordinary-text-001/native/TEXT.raw.txt"
inputs[relative] = "40d7f9ca52ea8ec370dbea0e88821d7122a58eb093d7d95530d1f35f79d5aeb5"
for name, expected in inputs.items():
    assert checker.digest(source / name) == expected, name
save(bundle / "SOURCE_INPUT_HASHES.json", inputs)
environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
reproductions = []
for script, receipt in checker.AUDITS:
    result = subprocess.run(
        [sys.executable, "-B", str(bundle / script)],
        cwd=source, env=environment, capture_output=True, text=True,
        timeout=120, check=True,
    )
    assert json.loads(result.stdout) == checker.read(bundle / receipt), script
    reproductions.append({"script": script, "receipt_matches": True,
                          "stdout_sha256": hashlib.sha256(result.stdout.encode()).hexdigest()})
save(bundle / "VALIDATION.json", {
    "created_at": datetime.now(timezone.utc).isoformat(),
    "status": "PASS preserved exports, source hashes and exact three-audit receipt reproduction",
    "source_project": str(source),
    "retained_state_exports": len(checker.EXPORTS),
    "source_inputs_reverified": len(inputs),
    "successful_audits_reproduced": reproductions,
    "failed_attempt_preserved_separately": True,
    "earlier_findings_note_is_reconstructed": True,
    "earlier_missing_script_bytes_recovered": False,
    "new_model_calls": 0,
    "source_project_files_written": 0,
    "current_interpreter": sys.version,
    "windows_execution_verified": False,
    "independent_semantic_adjudication": False,
    "historical_state_reconstruction_or_native_replay_verified": False,
    "next_action": "Copy intact bundle to a new Windows evidence directory when writable, verify it, then append canonical notes.",
})
for path in bundle.rglob("*"):
    os.chmod(path, 0o700 if path.is_dir() else 0o600)
manifest = {
    path.relative_to(bundle).as_posix(): checker.digest(path)
    for path in sorted(bundle.rglob("*")) if path.is_file()
}
save(bundle / "MANIFEST.json", manifest)
verification = checker.verify(bundle, source)
archive = bundle.with_suffix(".zip")
with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as stream:
    for path in sorted(bundle.rglob("*")):
        if path.is_file():
            stream.write(path, arcname=bundle.name + "/" + path.relative_to(bundle).as_posix())
os.chmod(archive, 0o600)
with zipfile.ZipFile(archive) as stream:
    assert stream.testzip() is None
    assert len(stream.namelist()) == len(manifest) + 1
    for path in sorted(bundle.rglob("*")):
        if path.is_file():
            name = bundle.name + "/" + path.relative_to(bundle).as_posix()
            assert stream.read(name) == path.read_bytes(), name
archive_hash = checker.digest(archive)
save(Path(str(archive) + ".sha256"), archive_hash + "  " + archive.name + "\n")
print(json.dumps({
    **verification, "bundle": str(bundle), "archive": str(archive),
    "archive_bytes": archive.stat().st_size, "archive_sha256": archive_hash,
    "audits_reproduced": len(reproductions),
    "preserved_file_count": len(manifest) + 1,
}, indent=2))
