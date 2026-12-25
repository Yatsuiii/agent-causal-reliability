"""Carry typed CHANGE records from one handoff note to the next in code, so that no writer has to be told to copy them.
Records from the received note always travel. A writer may add one, but never one that says a signed record was seen: only code that checked a signature may say so.
A record is found anywhere in a note, also inside a sentence (Qwen put 2 of 24 there in HY4)."""
import json, re
START = re.compile(r"\bCHANGE\W{0,4}?(?=\{)")

def split(note):
    """(prose, records). A record is its text from CHANGE to the closing brace; if the JSON does not parse, to the end of the line."""
    prose, found, i = [], [], 0
    while m := START.search(note, i):
        try: end = json.JSONDecoder().raw_decode(note, m.end())[1]
        except ValueError: end = note.find("\n", m.end()) if "\n" in note[m.end():] else len(note)
        prose.append(note[i:m.start()]); found.append("CHANGE " + note[m.end():end].strip()); i = end
    return "".join(prose + [note[i:]]).strip(), found

def lines(note): return split(note)[1]

def demote(record):
    """A record added by a writer, with signed_record_seen set to false. One that does not parse is kept as it is: readers treat it as an unreadable report and stop."""
    try: d = json.loads(record[len("CHANGE "):])
    except ValueError: return record
    return "CHANGE " + json.dumps({**d, "signed_record_seen": False})

def carry(received, written):
    """The note to pass on: the writer's prose, then every record received, then the records that the writer added, each on its own line."""
    old = list(dict.fromkeys(lines(received))); prose, added = split(written); new = []
    for r in added:
        if r not in old and (d := demote(r)) not in old + new: new.append(d)
    return "\n".join([prose, *old, *new])
