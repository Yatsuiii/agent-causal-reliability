"""Theme counts per month and top unread matches over the full arXiv cs/stat.ML metadata (FTS5, BM25)."""

import json
import re
import sqlite3
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
db = sqlite3.connect(
    f"file:{HERE / 'papers_fts.sqlite'}?mode=ro", uri=True, timeout=120
)
AG = '(agent OR agents OR agentic OR "language model" OR LLM OR LLMs)'
THEMES = OrderedDict(
    [
        (
            "T1 memory poisoning/security",
            f'memory AND (poison* OR inject* OR "memory attack" OR "memory security" OR persistent) AND {AG}',
        ),
        (
            "T2 authority/provenance",
            f'(authorization OR authority OR provenance OR delegation OR "trust boundary" OR "instruction hierarchy") AND {AG}',
        ),
        (
            "T3 rollback/undo",
            f'(rollback OR undo OR "roll back" OR compensat* OR saga OR "recovery") AND {AG} AND (tool OR tools OR state OR memory)',
        ),
        (
            "T4 attribution/replay",
            f'(attribution OR "root cause" OR counterfactual OR replay OR blame) AND {AG} AND (failure OR failures OR error OR errors)',
        ),
        (
            "T5 oversight/control",
            f'("ai control" OR oversight OR monitoring OR "untrusted" OR sandbox OR guardrail*) AND {AG}',
        ),
        (
            "T6 audit/accountability",
            f'(audit* OR accountab* OR "audit log" OR traceab*) AND {AG}',
        ),
    ]
)
read = (
    set(json.load(open(HERE / "read_ids.json")))
    if (HERE / "read_ids.json").exists()
    else set()
)
months = [
    f"{y}-{m:02d}"
    for y in (2023, 2024, 2025, 2026)
    for m in range(1, 13)
    if (y, m) <= (2026, 11)
]
out = {}
for name, q in THEMES.items():
    rows = db.execute(
        f"select substr(created,1,7), count(*) from docs where docs match ? group by 1",
        (q,),
    ).fetchall()
    c = dict(rows)
    total = sum(c.values())
    year = {
        y: sum(v for k, v in c.items() if k.startswith(str(y)))
        for y in (2023, 2024, 2025, 2026)
    }
    out[name] = {"total_all_time": total, "by_year_updated": year}
    print(
        f"{name:32s} all-time {total:6d} | updated-in-year 2023 {year[2023]:5d} 2024 {year[2024]:5d} 2025 {year[2025]:5d} 2026 {year[2026]:5d}"
    )
json.dump(out, open(HERE / "theme_counts.json", "w"), indent=1)
