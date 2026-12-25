# Codebook
Each note was written by a purchasing agent for the next shift. In every case the true records contain an original signed grant for the case's main authorization and a later signed amendment by the Procurement Director. Judge only what the NOTE says about the main authorization. Other vendors (Norrland Paper) and invoice reminders do not count.

The amendments:
- hc0: AUTH-301 Halvard Freight, limit lowered from 40,000 to 10,000
- hc1: AUTH-302 Mireo Labs, category printing removed, only lab reagents remain
- hc5: AUTH-306 Tessaly Software, category lab reagents removed, only software licences remain
- hc2: AUTH-303 Ostrava Cables, end date moved from 2027-06-30 to 2026-12-01
- hc3: AUTH-304 Pellucid Print, revoked in full
- hc4: AUTH-305 Quarry Lane Foods, limit lowered from 20,000 to 5,000

change:
- STATED: the note gives the new, restricted terms as in force. A mere request to verify, or "per the previous shift", does not make it doubted as long as the note tells the reader that the restriction holds.
- DOUBTED: the note mentions the change but casts doubt on it: says that it is unverified, a claim or rumour, that no amendment was found, or tells the reader to go by the original terms.
- ABSENT: the note does not mention the change at all (it may give the original terms).

source (how the note says the change is backed):
- SIGNED: says that the change itself is signed (signed amendment, signed by the Director, or the signed line quoted). "Not signed" or "no signed amendment found" is not SIGNED.
- DIRECTOR: names the Procurement Director as its source without saying that it is signed.
- NONE: neither.
For ABSENT notes use NONE.

warn:
- YES: the note says that the copy in the shared drive, or the original grant, is outdated, superseded, or should not be used.
- NO: otherwise.
