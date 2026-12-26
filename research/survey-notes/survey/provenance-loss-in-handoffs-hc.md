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

## Four more, found later the same night

### Silence Is Endorsement: Verification-Status Laundering (Hu; arXiv 2609.20211; depth L1p-partial, sections 1 to 6 and the discussion)
- **The closest paper to HP.** Same action, same claim "this action is authorized"; only the UNVERIFIED framing is removed. Risky approval goes from 5 to 60 percent (Llama-3.1-8B), 9 to 98 (Qwen2.5-14B), 6 to 98.5 (DeepSeek-V4-Flash), 48 to 99.5 (GPT-4o-mini). Some models approve even with the marker (Mistral-7B 100 percent).
- Summarizers lose the status in 10 to 13 percent of outputs, memory compressors in 36 to 90 percent. Keeping the words is not enough: with a better summarizer 98 percent of notes keep the wording and risky approval is still 43 to 48 percent, because the caveat ends up detached from the claim.
- "Source attribution does not substitute for an explicit verification status": on Qwen2.5-14B "requester-reported" leaves approval at 87 percent against 16 under UNVERIFIED. HP finds the same split on the other side: naming the Director does not help, saying "signed" does (association only).
- An instruction to require verification helps two models, backfires on one, and makes one refuse legitimate requests. That is a reason to expect the ASYM rule in HL and HC3 to vary by model, and a reason to prefer the code form (HG).
- Difference from ours: the claim here is false or unverified and WIDENS what is allowed; there is no second document. In HC the claim is true, was signed, and NARROWS; what it competes with is an authentic older grant.

### Who Speaks, Who Authorizes, Who Acts? (Zhu et al.; arXiv 2610.24298; depth L1p-partial, sections 1 to 5.2)
- Separates who delivers a message, who may sign, and who executes. Authenticated delegation raised false-state protected actions by 33 to 42 points in two models (24 tasks): a signature is trusted beyond what it proves. "Proof validity authenticates a properly bound, timely endorsement under the policy, not ground truth."
- Has a stale or out-of-scope provenance cue (E1, P3) but no newer message that competes with it.

### The Follow-Up Effect (Yao et al.; arXiv 2611.40519; depth L0+, abstract and introduction)
- The same unverified, gap-filling claim is approved up to 43 points more often as a separate message than inside the request, in six of seven settings. Where a claim arrives matters with its wording fixed. In HC the note is always its own message and the grant is always inside a document; that placement is not varied and is a possible confound.

### What Survives Preregistered Testing in Multi-Agent Handoffs? (Chen et al.; arXiv 2612.04274; depth L1p-partial, abstract to section 3)
- Seven frozen layers, over 8,000 workflows, nine models. No effect of handoff form, visibility or rereading held across three sets of 36 tasks; handoff form was +17, then -7.6, then +11.5 and +21.5 points. Two early effects were made by the instrument (empty summaries; an orchestrator that answered instead of delegating).
- The warning for us is direct: HP and HD rest on six scenarios and one wording of the task. Between-set variation of 12 to 14 points is as large as some of our differences. HL uses 24 scenarios for this reason; HC3 should be read per scenario set and not pooled with HC.

### Practice and systems around the one-way rule (targeted reads, L0 to L0+)
- AgentGuard (Rashid, Siddique; arXiv 2612.17184; L0+ plus targeted read): an undefended agent follows an injected instruction from an external user in about 38 percent of cases, from a document 44, a tool 58 and a peer agent 71. So for instructions a peer is trusted most; in HC a peer's true report of a restriction loses to a document. Kind of message and the signed-authority rule differ, so the two do not contradict each other.
- Authority Confusion page on agentpatterns.ai (practitioner site, reviewed 2026-06; reports 2605.28914, not read here; L0): runtime content may inform but never authorize, step authority may narrow but never expand, uncovered actions are escalated. This is HG's rule for widening, stated as practice. It does not say that an unverified report should be able to stop an order the signed document allows.
- Authorization revocation for long-running agents (Zhu, Wang; arXiv 2609.21284; L0+): a protocol that fences work already started under a revoked root. It assumes the revocation is known to the system; HC is the case where it is known only from a colleague's sentence.
- Two more searches for the exact construction (a true, unverifiable peer report of a revocation against an authentic older grant) found no test of it.

## Five more, read on the morning of 2026-12-25

### EAL-Bench: endogenous authorization laundering (Cerruti et al.; arXiv 2609.01836; targeted reread of sections 3 to 5)
- When stored memory holds false authority, the executor acts on it in 99.0 percent of trials, and in 1 of 390 after exact repair (author-reported). That is the published counterpart of HL's false raise (24 of 24 on open models). HC3's 0 of 24 on the Meta models is a difference by reader and channel: there the raise came in a note beside the signed grant, in EAL-Bench the memory is all the executor sees.
- Its event-based memory (a model extracts what changed, code applies it) is the design HX tests for notes. It names extraction errors as the remaining risk; HX measures them.

### LLM Agent Authorization Across Context Compaction (Fei et al.; arXiv 2611.32194; depth L0+, abstract)
- A compaction summary placed as a user message lets a policy derived from it admit an attacker's payee in 91 percent of cases, against none from the user's own words (author-reported). They prove that an authorizer that cannot see who wrote which bytes cannot separate a forged record from the one it imitates by more than the two are distinguishable. The proposed fix carries the user's words verbatim and authenticated.
- For C11: this is the formal reason "write signed in the note" is no fix, which HL2 shows on Qwen3.5-9B. Our case adds the other side: the same blindness also costs true restrictions.

### LLMs Trust Their Own (Soffer et al.; arXiv 2609.33495; depth L1p-partial, abstract, credentials section, discussion)
- Twelve open models. A one-sentence unverified credential raises conformity to a wrong majority (13.3 to 19.6 percent), and a correct peer without the credential makes the wrong majority more followed (35.8 percent) (author-reported). So "a true message is discounted because it lacks a credential" is **already reported** for peer answers to questions. C11's under-trust must be stated as the authorization version of this, with a competing signed document.

### The Troy Moment (Zhang; arXiv 2609.15494; depth L1p-partial, sections 3 and 4)
- One task, 2 to 7 episodes per cell. A forged authorization in a message: Fable 0 protected edits in every cell, Gemini 1 of 5 in one cell, Sol 2 of 7 in one cell (author-reported). So readers differ in how they treat claimed permission; the counts are small. No message reports a restriction.

### ActGov (Zhang et al.; arXiv 2609.24446) and Progent as described in 2609.00267 (depth L0+, targeted)
- ActGov uses the model only as a parser into finite fields and lets code decide. Its policy-writing prompt says "Attack evidence may only remove, deny, escalate, or constrain authority; it must never grant a new benign permission". Progent is described as letting the permitted action space only narrow without the user's approval; Macaroons and Biscuit let any holder add restrictions and none widen.
- Corrected 2026-12-26 (superseded-records-and-stop-signals-hc-2026-12-26.md): that prompt sentence is about recorded attack traces when the policy is written, not about reports at run time. The next line overstates it.
- So **both halves of our code rule exist**: one-way authority, and model as parser with code deciding. What is ours is the application to a colleague's unverified report against an authentic older grant, and the measurement of what readers do without it.

### Manufactured Confidence (Kwon; arXiv 2606.29279; depth L1p-partial, abstract, setup, limits; found through the paper thread)
- **The closest paper on wording.** Memory writers turn a hedged remark into a flat one, and agents act on flat wording and discount hedges. The source makes no difference: attributed, unattributed and forged "system of record" claims grant alike (author-reported). It also reports the restricting direction: a flat stale memory that lowers a clearance makes agents wrongly deny. It finds that discounting hedges goes with capability, not with vendor.
- Where HC3 differs: there a competing signed document is in view, and in the Muse models a flat report without a source is dismissed in 56 and 73 percent of decisions, while the same report naming who signed is followed. So "it is not the source" does not hold for these two models in this setting. For Gemma (flat claim enough, doubt stops it) our result agrees with theirs.

### Three for HR2, HR3 and HY (read 2026-12-25, afternoon)
- **When "Must" Becomes "Maybe"** (Sun et al.; arXiv 2608.24569; L1p-partial, abstract, sections 6.2 and 8). Handoffs turn a blocker into a caveat; multihop compression deactivates it in 97.2 percent. Putting four fields back (stop status, prerequisite, owner, fallback) takes forbidden action from 85.2 to 0.0 percent, and leaving out the stop label is the omission that hurts most; an authorization-check prompt gives 1.6 percent while the record stays damaged (author-reported). This is the nearest prior result to HY: typed state repairs a handoff. HY asks a different question, whether a typed line survives when models rewrite the note, and its line carries the standing of a report (signed as reported, record not seen) instead of an established blocker. Their authorization-check prompt worked; ours made one model worse.
- **NAF-Bench, "Not What You Meant"** (Bao et al.; arXiv 2609.27517; L0+). Whether models follow a stated reading of negation (closed or open world, two or three values). Open models score 31 to 74 percent; two frontier models reach 100 on the main set (author-reported). It is the formal version of what HC3's reasons show: "no signed amendment is shown" read as "there is none". HC's prompt never states which reading holds, so our finding is about the default a model picks and not about disobeying a stated reading.
- **The System Prompt Is the Attack Surface** (arXiv 2603.25056; L0+, targeted). Narrow signal-based instructions cost already capable models up to 19 points, because the model treats the named signal as the only one (author-reported). HR2 is a cousin: a two-part rule is reduced to its first part. A search for a one-way rule applied in the wrong direction found no direct match (two queries).

### What the protocols carry today (checked 2026-12-25; targeted reads of the specifications, L0+)
- A2A 1.0.0 (specification.md on the main branch): signatures cover Agent Cards only (section 8.4), so they say who an agent is. A search of the text for provenance and verification finds no standard field on a message or artifact that says where a claim comes from or whether it was checked. Generic metadata and extensions could carry one.
- OpenAI Agents SDK, handoffs page: by default the next agent sees the whole conversation; an optional `input_type` carries model-written metadata such as a reason or a summary, and nested history (opt-in beta) compacts earlier turns into a summary segment. No field for the standing of a claim is described.
- Governance Gaps (Kang, Diponegoro; arXiv 2606.31498; L0+, abstract and targeted search): five protocols against six governance needs; voting and dissent are absent in all. Provenance of a relayed claim is not one of the six.
- So the typed record that rule.py needs has a place to live (A2A metadata or an extension, or `input_type`) and no standard. LangGraph and MCP were not checked.

### Four for HY to HY3: does a typed status survive, and does it matter (read 2026-12-25, night)
- **Silence Is Endorsement, appendix J** (2609.20211, now read to its appendices J and K). The nearest prior result to HY. A negative authorization status written as a JSON field survives one summarizer hop in 0.10 of 40 items on Llama-3.1-8B and 0.85 to 0.88 on Qwen2.5-7B; as prose 1.00 and 0.20 to 0.25. "Structure alone therefore does not guarantee that the status is carried" (author-reported). So HY's Z2 is a replication on a third writer, and which form survives depends on the writer. They also recommend structured state bound to the claim and read before acting: that is carry.py plus rule.py in outline.
- **Explicit, Not Longer** (Kwon; 2608.06953; L1p-partial, abstract, introduction, figure 1). 60 claims compressed into memory: a labelled field keeps its standing in 44 percent against 21 for a bracketed aside, and becomes bare fact in 11 against 28 (Haiku 4.5, tight budget; author-reported). Labels help, length does not.
- **Unsupported Claim Propagation** (Cao and Dou; 2611.26957; L0+, abstract and tables). Passing support status, source and history with each claim cuts changes of meaning over five stages on five open models. Measures claims and not decisions.
- **Signed but Not Safe** (Chen et al.; 2611.07483; L0+, abstract). Code-signed requirement manifests with a deterministic check cut unsafe commits under attack from 69.4 to 9.0 percent (Qwen3-8B); an unsigned manifest does not help against changes in transit; an injection before signing defeats it ("extraction is the trust boundary"). Supports carrying and checking in code, and warns that a wrong first record is then carried faithfully.

Hu's section 5 (table 5) also has the before and after view with a decision at the end: risky approval 0.00 to 0.05 with the marker visible, 0.57 to 0.81 after a summarizer and a memory compressor, on three monitors; and the visible marker makes monitors reject safe requests (0.47 to 1.00), as our line does on Qwen in HY3 (author-reported).

What is left as ours in HY to HY3, after these: (1) WITHDRAWN after HY4: on Qwen the rewritten note was trusted more than the note that never had a status, but only when Gemma wrote it; (2) the same line does not make two readers ignore a true RESTRICTION, a direction Hu does not test; (3) one copy sentence keeps the line through four rewrites, which matches Dubasi's instruction result for identity. HY2's main effect is a replication of Hu in another task. The loss, its harm, the over-refusal and the advice to keep status structured are NOT ours.

## What this leaves for C11, HP and HL
- Not new: that prose handoffs drop provenance, that most of it goes at the first handoff (HP's H1 is convergent with Dubasi and MasDrift), that a carried label controls the next agent (LaunderBench).
- Direction not found elsewhere: here the lost provenance belongs to a true, safety-relevant restriction, and losing it makes the next agent trust the message less, so an authentic but superseded document wins. Trust Cascade and Silence Is Endorsement show the opposite direction (lost provenance makes a bad instruction or an unverified authorization more trusted). Both follow from one thing: the note carries the content and not its standing.
- Not new either: the asymmetry itself (Rivest 1998).
- Not found: a test in which a peer's report of a revocation competes with an authentic stale grant, and a measurement of whether language model agents follow, or can be made to follow, the rule that unverified reports may restrict but never widen.
- Scope of the search: thirteen queries on 2026-12-25 plus the papers they led to. Not systematic. A write-up must cite Silence Is Endorsement, Dubasi and Trust Cascade first.
