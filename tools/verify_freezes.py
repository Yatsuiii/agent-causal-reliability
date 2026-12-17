"""Check every research/**/FREEZE*.sha256 against the files it lists.

A path listed more than once in one freeze file passes if the current file
matches any of its listed hashes (some freeze files were appended on re-freeze).
Mismatches already recorded in tools/freeze_known_drift.txt are reported but do
not fail. Exit code 1 if any other listed file is missing or changed.

Usage: python3 tools/verify_freezes.py [--all]
"""
import collections
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KNOWN = Path(__file__).with_name("freeze_known_drift.txt")


def read_freeze(path):
    entries = collections.defaultdict(list)
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, name = line.split(None, 1)
        entries[name.lstrip("*")].append(digest)
    return entries


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root=ROOT):
    """Return (ok, drift) where drift is a list of (freeze file, listed path, reason)."""
    ok, drift = 0, []
    for freeze in sorted((root / "research").rglob("FREEZE*.sha256")):
        for name, digests in read_freeze(freeze).items():
            target = (freeze.parent / name).resolve()
            if not target.exists():
                reason = "missing"
            elif sha256(target) in digests:
                ok += 1
                continue
            else:
                reason = "changed"
            drift.append((freeze.relative_to(root).as_posix(), name, reason))
    return ok, drift


def known_drift():
    if not KNOWN.exists():
        return set()
    rows = set()
    for line in KNOWN.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            freeze, name = line.split()[:2]
            rows.add((freeze, name))
    return rows


def main():
    ok, drift = check()
    known = known_drift()
    new = [d for d in drift if (d[0], d[1]) not in known]
    print(f"{ok} listed files match")
    if "--all" in sys.argv:
        for d in drift:
            print("known" if (d[0], d[1]) in known else "NEW  ", *d)
    else:
        print(f"{len(drift) - len(new)} known mismatches (see {KNOWN.name})")
    for d in new:
        print("NEW", *d)
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
