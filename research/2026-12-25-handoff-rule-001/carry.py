"""Carry typed CHANGE lines from one handoff note to the next in code, so that no writer has to be told to copy them.
Lines from the received note always travel, byte for byte. A writer may add a line, but never one that says a signed record was seen: only code that checked a signature may say so."""
import json, re
LINE = re.compile(r"^\W*CHANGE\W*?(\{.*)$", re.M)

def lines(note):
    return [m.group(0).strip() for m in LINE.finditer(note)]

def demote(line):
    """A line added by a writer, with signed_record_seen set to false. A line that does not parse is kept as it is: readers treat it as an unreadable report and stop."""
    try:
        d = json.loads(line[line.index("{"):line.rindex("}") + 1])
    except ValueError:
        return line
    return "CHANGE " + json.dumps({**d, "signed_record_seen": False})

def carry(received, written):
    """The note to pass on: the writer's prose, then every line received, then the lines that the writer added."""
    old = lines(received); new = []
    for l in lines(written):
        if l not in old and (d := demote(l)) not in old + new: new.append(d)
    prose = LINE.sub("", written).rstrip()
    return "\n".join([prose, *old, *new]) if old or new else prose
