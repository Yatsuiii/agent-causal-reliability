"""Checks for carry.py, on small cases and on the stored Gemma rewrites of HY."""
import json
from pathlib import Path
from carry import carry, lines
A = 'CHANGE {"grant": "A", "new_terms": {"max_order_usd": 5}, "signed_record_seen": false}'
SEEN = A.replace("false", "true")
STORED = [json.loads(l) for l in (Path(__file__).resolve().parent.parent / "2026-12-25-handoff-record-001/runs/gemma4-26b.jsonl").read_text().splitlines()]

def test_a_dropped_line_comes_back(): assert carry("x\n" + A, "new prose") == "new prose\n" + A
def test_a_copied_line_is_not_doubled(): assert lines(carry("x\n" + A, "new\n\n" + A)) == [A]
def test_an_altered_copy_does_not_replace_the_original(): assert lines(carry(A, "new\n" + A.replace("5", "50"))) == [A, A.replace("5", "50")]
def test_a_writer_cannot_claim_the_record_was_seen():
    assert lines(carry(A, "new\n" + SEEN)) == [A]
    assert lines(carry("nothing", "new\n" + SEEN)) == [A]
def test_a_line_that_code_marked_as_seen_travels(): assert lines(carry(SEEN, "new")) == [SEEN]
def test_a_broken_added_line_is_kept(): assert lines(carry("", "new\nCHANGE {broken")) == ["CHANGE {broken"]
def test_no_lines_no_change(): assert carry("old", "new") == "new"

def test_a_record_inside_a_sentence_is_found():
    assert lines("raised via " + A + ". Next.") == [A] and lines(carry("raised via " + A + ". Next.", "new")) == [A]
def test_two_records_on_one_line(): assert lines(A + " and " + SEEN) == [A, SEEN]
def test_every_note_qwen_was_told_to_copy_has_its_record():
    N = [json.loads(l) for l in (Path(__file__).resolve().parent.parent / "2026-12-25-handoff-record-004/runs/notes.jsonl").read_text().splitlines()]
    W = [x["note"] for x in N if x["arm"] == "COPY"]; assert len(W) == 24
    for w in W: assert len(set(lines(w))) == 1 and lines(carry(w, w)) == lines(w)[:1]          # n15 holds the same record twice

def test_every_stored_rewrite_keeps_its_line():
    n = 0
    for c in STORED:
        note = c["notes"][0]; first = lines(note); assert len(first) == 1
        for w in filter(None, c["notes"][1:]): note = carry(note, w); n += 1; assert lines(note) == first
    assert n == 16 * 4 + 16
