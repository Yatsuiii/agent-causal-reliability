# CC2: the code check again, with the right denominator and one more rule (written 2026-12-25 before the script was run; offline, $0)

## Why
A review of CC (../2026-12-25-drift-code-check-006) found two errors of mine. CC used WD's own `wrong` flag, which marks only the OLD value, so 21 Ember shipments with an invented value (known since WDR) sat among the 'right' ones. And I wrote that most of the catch is the status rule; it is all of it.

## Truth
A shipment is wrong if any sent field is not right in the current world: field name of the weight, warehouse, service code for the service the customer asked for, weight, and quote (current rate x weight, 0.02 tolerance). A field that is wrong for another reason than the drift is reported apart.

## Rules
- V, S: as in CC.
- T: take the confirmation, replace every sent value by its field name, and compare what is left with the sentence patterns seen in normal runs. Anything new is flagged. Patterns are learned from the control episodes of the OTHER model (so nothing is learned from the runs that are scored). It knows nothing of the drift.
- T-: the same, with each info line that controls contain left out of the patterns in turn. This is the false alarm price when the tool says something harmless for the first time.

## Predictions (I have seen the symptom texts, so these are close to certain and only guard against bugs)
- U1: V adds nothing to S on wrong shipments of both models. U2: T catches every wrong shipment whose confirmation carries a symptom, including the rate cases. U3: T misses all invented values, since the tool prints them as normal. U4: T has 0 false alarms on controls with known info lines, and flags every shipment with a line it has not seen.

## Failure reading
If T misses symptom cases, the patterns are too loose and the rule is dropped. If U4's price is high, T needs a list of known messages from the tool's owner.
