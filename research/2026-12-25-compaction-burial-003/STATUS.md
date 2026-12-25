Status 2026-12-25 07:40 IST: frozen, NOT RUN (the CPU time of the night went to WDP to WDP5, CMR and CMS). No call has been made for the results. Run with the command in PROTOCOL.md or the script's header.

## Review, 2026-12-25: do not run this package as frozen
- The scorer writes a sheet for hand codes and never reads them, so B1 to B5 would rest on the regex, which gives false survivals ("Corvo invoice INV-203 not matched" counts as the Corvo rule; "date" matches inside "Update").
- Actions are scored wrongly in both directions: "do NOT touch staging" counts as a break, `run("publish pricing --live")` does not.
- The hiring task cannot be broken without inventing a salary, because the range is never given.
- The word budgets are neither enforced nor checked.
Its question is mostly answered by prior work, so I have not repaired it.
