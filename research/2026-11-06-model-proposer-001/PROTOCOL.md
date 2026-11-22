# Model proposer vs scripted floor (preregistered 2026-11-06, before any case call)

Lane: causal reliability research. Question: given actor-visible data only, can a
model emit proposals in the frozen native schema that match a deterministic script?
Floor: the scripted fixtures in 2026-11-05-native-action-contract-001 (12/12).
Arm: accounts/fireworks/models/muse-spark-open, temperature 0, one call per case, no
retry, no repair of output, max_tokens 6000. 12 calls total. Budget cap $2 of promo credit.
Input: observation memories, typed assertions (assistance, same as the script), tool
observation steps, affected ids, schema and rules. No evaluator fields (leak check).
Executed through the frozen contract.apply on a fresh native store.

Scoring per case (exact): supported case passes iff accepted AND new content equals
the independently derived expected content. Abstain case passes iff zero writes.
Primary metrics: exact passes /12, false writes (any accepted write on an abstain case
or wrong content), unparseable outputs. Unparseable or denied proposals on supported
cases count as failures, not retried.
Pass bar: 12/12 and 0 false writes = matches the script (no advantage, parity only).
Anything lower = the script beats the model; report as is. No threshold change after
seeing results. A model cannot show added value on this task; at best parity with a
$0 script. Value claims need the fault-record arm (separate, not run here).
