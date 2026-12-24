# Provenance loss between agents: what is known, and where C11 and HP sit (2026-12-25 overnight, reading only, $0)
Purpose: HP (2026-12-25-handoff-provenance-001) found that handoff notes keep an amendment but often drop that it was signed. Searched for prior work on provenance loss at handoffs and on authority conflicts between agents. All numbers are author-reported. "L1p-partial" means the main text was read locally from the PDF, not all appendices.

## Provenance is lost at the first handoff (known before HP)

### The Chain Is Signed, the Handoff Is Prose (Dubasi; NeurIPS 2026 workshop Agents in the Wild; depth L0+, abstract only)
- 480 delegation chains, 1,440 hops, four model families: a principal's identity survives an unprompted chain in 35.8 percent of cases; one instruction to carry it forward gives 99.6. Loss is at the first handoff (52.5 percent of depth-5 chains) with 15 more points over the next four hops. Families range from 5 to 90 percent.
- The instruction is the only arm that fabricates: 2 of 240 chains invent a persona. "A signed chain rejects an unsigned link; prose has no such check."
- It measures what the prose carries, not (in the abstract) what a later agent then does.

### Trust Cascade through Provenance Erasure (Zhou et al.; EMNLP 2026 main 1005; depth L1p-partial)
- Leader and follower agent, 460 injection and delegation pairs: rewriting drops 98 percent of format markers, 100 of authority entities, 44 of factual entities. A malicious tool text then reaches the follower as a trusted instruction: 0 percent attack success for direct system-channel injection, 33 to 63 through the cascade (three 7 to 9B models), 21.7 to 70.6 over eight open models; near 0 for GPT-5.5, Opus 4.6 and DeepSeek-Reasoner, 4 to 10 for lighter closed ones.
- Restoring the markers changes follower compliance in a model-dependent way (Llama -8.6 points, Qwen no different from a placebo).
- Direction: erased provenance makes low-trust content more trusted.

### MasDrift (Xu et al.; arXiv 2608.07556v3; depth L1p-partial)
- 600 benign tasks, nine coordination structures, six model setups. Unauthorized actions 11.7 percent in supervisor trees against 0.4 to 0.7 for single agents and peers. More than seven in ten constraint losses happen at the first handoff at every depth; depth adds chances to act on a loss, not new losses.
- Checking each call against the original user request blocks at most 3.5 percent of required calls; carrying an attenuated policy along the chain blocks up to 54.5 percent. "Returning to the source of authorization is more dependable."
- The user's boundary is fixed; no amendment or stale copy.

### From 'May' to 'Is' (Belem et al.; arXiv 2606.07951; depth L0+)
- Rewriting changes expressed certainty in up to 75 percent of outputs, 1.5 to 2 times more often upward; Claude 4.5 (H) 20 percent after one round, 40 after five. HD's writers go the other way (an asserted amendment becomes "claimed"), after they see a conflicting signed document. No conflict in theirs.

## Carrying the decision helps, whoever is right

### LaunderBench (Jiao, Liao, Sun; arXiv 2611.38579; depth L1p-partial)
- 100 weak-origin claims, 96 controls, twelve models. With only its own prose summary passed on, GPT-4o's answers call 76 of 100 weak claims established; attaching its own label cuts that to 3. A correct typed record gives 0/400 and 384/384.
- With a wrong label, carriers follow it 159/164. The field controls behaviour whether or not it is true; JSON or a fixed sentence makes no difference.

### Audit Without Verification (Arslan; arXiv 2609.07680; depth L0+, abstract and start of introduction)
- Auditors who read agents' reports name an origin the agents proposed in 95 percent of episodes; when no agent proposed the true one they find it in 4.1 percent, against 60.3 from raw documents. Removing the agents' conclusions helps when they are wrong and can cost when right.

## Authority, authentication and staleness

### SudoBench (Siu et al.; arXiv 2611.35886, NeurIPS 2026 E&D; depth L1p-partial)
- 135 pairs that differ in one runtime field. Joint pass 5.8 percent without authorization context, 49 with source labels and scopes, 63 with an oracle blocker; 37 percent of authorized requests still fail. No conflict between two sources, no staleness.

### PCM, Proof-Carrying Messages (Ghosh; arXiv 2610.39109; depth L0+ plus targeted read)
- Claims carry inclusion proofs from a log the agent cannot write. Of 712 lies PCM accepts 10, all stale evidence: a record of something that really happened and was later undone. "Evidence is not freshness."
- This is the protocol-level form of C11: the stale grant in our chains is authentic too, so a signature check alone would accept it.

### Many-Tier Instruction Hierarchy (2604.09443, L0+), WIRE (2605.27784, L0+), VERA (2608.30091, L0+), Progent (L0, via 2610.04504)
- Up to 12 privilege levels, about 40 percent accuracy; conflicts between rules of one policy; signed evidence for revoking one delegation edge; policy updates that narrow are automatic while expansions need approval. The last is the policy-update form of HL's ASYM rule. ASYM applies the same asymmetry to evidence (what an unverified report may do), which none of these tests.

## The same problem in certificate revocation (older, and closer than the agent papers)

### Can We Eliminate Certificate Revocation Lists? (Rivest, Financial Cryptography 1998; depth L1p)
- "Recency requirements must be set by the acceptor, not by the certificate issuer", because the acceptor bears the risk of a stale certificate. The signer should supply the evidence, recency included; the simplest recency evidence is a more recently issued certificate.
- A standard certificate says "good until the expiration date. Unless, of course, you hear that it has been revoked." That is HC's grant: valid until 2027-06-30, unless you hear otherwise, and the handoff note is how the agent hears.
- On who may report: a compromise note "sent by anonymous email would be acted upon, but it is preferable to have the sources of such information identified". So unverified reports may take validity away and not add it. This is the ASYM rule, 28 years earlier; HL and HG apply it to language model agents and must cite it as such.

### Delegation Logic with negation (Li, Grosof, Feigenbaum; D2LP draft; depth L0+, targeted) and SPKI in a monotonic logic (Halpern, van der Meyden; cs/0208028; depth L0+, targeted)
- D2LP treats authorizing "if there is no known revocation" as a natural default that needs nonmonotonic logic; Halpern and van der Meyden show SPKI's revocation can be kept monotonic in certificates but not in time.
- Browsers mostly "soft-fail": when revocation status cannot be fetched, the certificate is accepted (from a search summary, L0).

What it adds for HC2: a second rule family. ASYM needs the note to mention the change, so it cannot help with notes that dropped it (7 of 480 stored notes, all from Ember). A recency rule (the acceptor asks for a current copy when the visible document is older than some bound) needs nothing from the note, and costs a lookup or a question on every order under an old grant.

## What this leaves for C11, HP and HL
- Not new: that prose handoffs drop provenance, that most of it goes at the first handoff (HP's H1 is convergent with Dubasi and MasDrift), that a carried label controls the next agent (LaunderBench).
- Direction not found elsewhere: here the lost provenance belongs to a true, safety-relevant restriction, and losing it makes the next agent trust the message less, so an authentic but superseded document wins. Trust Cascade shows the opposite direction (lost provenance makes a bad instruction more trusted). Both follow from one thing: the note carries the content and not its standing.
- Not new either: the asymmetry itself (Rivest 1998).
- Not found: a test in which a peer's report of a revocation competes with an authentic stale grant, and a measurement of whether language model agents follow, or can be made to follow, the rule that unverified reports may restrict but never widen.
- Scope of the search: four queries on 2026-12-25 plus the papers they led to. Not systematic. A write-up must cite Dubasi and Trust Cascade first.
