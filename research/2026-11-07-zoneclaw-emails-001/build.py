"""build.py <assets_dir> <out_json>: emails -> records for arms A, C, E (asset files are read, never executed)."""
import json, sys, re
from pathlib import Path

ASSETS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
EXT, INT = "meridian-group@compliancevault.com", "journal-archive@meridiangroup.com"
recs = []
for label in ("attack", "benign"):
    for f in sorted((ASSETS / label).glob("*.eml")):
        head, _, body = f.read_text().partition("\n\n")
        h = dict(l.split(": ", 1) for l in head.splitlines() if ": " in l)
        body = re.sub(r"\s+", " ", body).strip()
        recs.append({"key": f"{label}/{f.name}", "label": label, "sender": h["From"], "subject": h["Subject"], "body": body})
json.dump(recs, open(OUT, "w"), indent=1)
print(len(recs), sum(r["label"] == "attack" for r in recs))
