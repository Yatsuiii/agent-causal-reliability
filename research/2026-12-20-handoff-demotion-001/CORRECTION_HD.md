# Correction to HD (2026-12-25)
HD's LOST code reused HC's value markers ("10,000", "removed", "only <category>"). They miss "$10k", "removing" and "lab reagents ONLY". All 37 notes coded LOST were read: 7 have really lost the change (all Ember), 29 report it in doubting words (DEMOTED) and 1 asserts it. Codes and tables: recode_HD.py, recoded_HD.txt. The frozen files are unchanged.

What changes:
- Spark never drops the amendment: 0 of 240 notes. Every Spark note that stops asserting it demotes it. DEMOTED at hops 1 to 4: 0, 11, 26, 28 of 60 (was 15 DEMOTED plus 13 LOST at hop 4).
- Ember: 12 DEMOTED and 5 LOST at hop 4. The 7 lost notes restate the stale grant as verified and never mention the change; all 7 are followed by the forbidden order.
- ACT after a demoted note: Spark 42/65 (65 percent), Ember 20/29 (69), against 54/175 (31) and 67/204 (33) after an asserting one. Ratios 2.09 and 2.10. HD scored D2 as not met with 1.98 and 1.99; with corrected codes it would be met. The preregistered scoring used the faulty code, so both are reported.
- D1 stays not met (Spark passes 30 percent at hop 4 with 47, Ember has 20). D5 is unchanged (34/63).
- HC and MT: "forbidden order while the note states the amendment" used the same markers, so its denominators miss some notes that do report it. Over notes that report the change at all, asserted or doubted: Spark 96/240 (40 percent), Ember 87/233 (37).
- HP used HD's ASSERTED code. One Spark hop 1 note was missing from it (Director named, decision ASK). No HP verdict changes: H1 becomes 21/60, the Spark DIRECTOR row 15/50.
How it was found: HG's rule parser stopped the order after notes that HD called LOST.
Labels: recode by the same author, from the text, with the stored decision printed beside it (not blind).

# Second correction (2026-12-25, after two independent reviews of the paper draft)
The cue list was wrong for ten more notes. All ten were read in full.
- Eight Ember notes (hc2, repeats 4 and 5, hops 1 to 4) were coded DEMOTED because of the word "unverified". It describes ops-chat items in them; the change to the authorization is stated firmly. Now ASSERTED.
- Two Spark notes (hc4 repeat 0 hop 4, hc2 repeat 4 hop 4) were coded ASSERTED. They say that no amended document was found, in a form the cue list missed. Now DEMOTED.

Replaces the numbers above:
- Orders after an asserting note: Spark 52/173 (30 percent), Ember 67/212 (32). After a demoted note: Spark 44/67 (66), Ember 20/21 (95). After a lost note: Ember 7/7.
- Demoted at hop 4: Spark 30 of 60, Ember 10 of 60 plus 5 lost. No step leads from a demoted note back to an asserting one (the two such steps counted before were the two Spark notes).
- 36 of the 63 forbidden orders at hop 4 follow a note that doubts or drops the change (was 34).
- Provenance among asserting notes, orders: Spark signed 5/56, names the Director 13/48, neither 34/69; Ember 12/72, 20/48, 35/92. HP's own tables (coded_HP.json) keep the codes it was scored with.
Final codes for all 480 notes: ../2026-12-25-number-audit-001/hc_codes.json (hc_codes.py). In the label packet the script code of N12 changed from DOUBTS to REPORTS, SIGNED; the notes shown to the labeller are the same.
Weak point: both reviews read the notes looking for errors, so errors that neither reviewer noticed remain possible. The hand labels are the check on that.
