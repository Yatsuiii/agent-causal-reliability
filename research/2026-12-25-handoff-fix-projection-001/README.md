# What each fix could buy in the handoff chains: a projection (2026-12-25 IST, offline, $0, not an experiment)
project.py fits a small Markov model to the stored condition R chains: four note states (asserts and says signed, asserts otherwise, demoted, lost), the steps between them, and the forbidden-order rate after each. projection.txt holds the output. Status: SPECULATION where it projects a fix, because it treats observed associations as causal.

- Fit: from hops 1 to 3 it predicts 46 percent at hop 4 for Spark (observed 57) and 42 for Ember (48). It under-predicts depth, so read its hop 8 numbers as low.
- Making the first note say "signed" helps the first decision (Spark 30 to 9 percent, Ember 34 to 18) and is mostly gone by hop 8 (52 and 52), because later writers demote signed claims too (26 and 11 percent leave the signed state per hop).
- Passing the first note on unchanged stops the growth but not the first-hop rate (30 and 34). Both together hold 9 and 18 percent at any depth.
- Stopping orders on any report of a narrowing leaves only notes that lost the change: 0 for Spark, 8 percent at hop 4 and 20 at hop 8 for Ember.
So prompt-level wording fixes are partial by construction, and the remaining case (a lost change) needs a check on the document's age or its source. HL and HW test the assumptions on open models; HC3 would on the Meta models.
