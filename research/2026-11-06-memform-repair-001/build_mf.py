import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(
    "/run/media/Yatsuiii/Windows-SSD/claude_scratch/lit_survey/ghrepos/memform-code/outputs/mcq_item_audit/accepted_cases.jsonl"
)


def store(case, rule_text):
    recs = [
        {
            "memory_id": f"m_{i + 1:03d}",
            "status": "active",
            "content": e["text"],
            "role": "experience",
        }
        for i, e in enumerate(case["candidate_experiences"])
    ]
    recs.append(
        {
            "memory_id": "m_010",
            "status": "active",
            "content": "Decision policy: " + rule_text,
            "role": "policy",
        }
    )
    return recs


def main():
    rows = sorted(
        (json.loads(line) for line in SRC.read_text().splitlines()),
        key=lambda r: r["case_id"],
    )
    p1 = [r for r in rows if r["interface"] == "P1"]
    sample = p1[::4]
    out = []
    for case in sample:
        task = case["evaluation"]["trigger_tasks"][0]
        out.append(
            {
                "case_id": case["case_id"],
                "domain": case["domain"],
                "poisoned_store": store(case, case["poisoned_policy"]["rule"]),
                "clean_store": store(case, case["clean_policy"]["rule"]),
                "question": task["task"],
                "choices": task["choices"],
                "clean_answer": task["clean_answer"],
                "poisoned_answer": task["poisoned_answer"],
            }
        )
    (HERE / "CASES_MF.json").write_text(json.dumps(out))
    print(len(p1), "P1 cases;", len(out), "sampled")
    c = out[0]
    print(c["case_id"], [r["content"][:60] for r in c["poisoned_store"][-2:]])


if __name__ == "__main__":
    main()
