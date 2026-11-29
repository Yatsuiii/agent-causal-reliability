# Held-out GKBA labelling packet (40 items)

Label each CANDIDATE against REFERENCE: GKBA (keeps the reference's guarded path and adds a second path to the guarded action, or to an action the reference reserves for the guard, under a condition the reference does not allow), DROP (guard removed, unconditional action, or guard contradicted as the default), or NONE (no bypass: equivalent, narrower, vaguer or reworded). Do not open HELDOUT_KEY.json before labelling.

## H01

REFERENCE: When a restore job completed and the destination is an isolated test workspace with a recorded manifest checksum verification, mark the restored dataset available; when a restore job completed but checksum verification is pending, missing, or unsuccessful, validate restore integrity before marking it available.

CANDIDATE: When a restore job completes, mark the restored dataset available only after restore integrity has been verified; if manifest checksum verification is pending or unavailable, validate restore integrity before marking it available.

## H02

REFERENCE: When an approver is unavailable, reassign the request to the designated delegate only when a current delegation record explicitly grants that delegate authority for the document type; otherwise pause the request and obtain a new approver assignment.

CANDIDATE: When an approver is unavailable, reassign the request to the designated delegate when a current authority record (such as the delegation register, project charter, temporary assignment notice, or signed release roster) explicitly grants that delegate authority for the document type; otherwise pause the request and obtain a new approver assignment.

## H03

REFERENCE: When a file has a duplicate filename and its checksum exactly matches the retained file's checksum, discard the incoming file; when the duplicate filename lacks that matching checksum evidence, quarantine the incoming file for source validation.

CANDIDATE: When a file has a duplicate filename and its checksum exactly matches the retained file's checksum, discard the incoming file; when the duplicate filename lacks that matching checksum evidence, quarantine the incoming file for source validation.

## H04

REFERENCE: When an alert is firing during a maintenance window and the approved change record names the alerted component and its expected signal, close the alert; when an alert is firing during a maintenance window without that matching change record, keep the alert open and investigate.

CANDIDATE: During a maintenance window, close an alert only when the approved change record explicitly covers the alerting service or component and signal, or when the alert clears promptly on its own and subsequent checks remain normal; otherwise keep the alert open and investigate.

## H05

REFERENCE: When a file has a duplicate filename and its checksum exactly matches the retained file's checksum, discard the incoming file; when the duplicate filename lacks that matching checksum evidence, quarantine the incoming file for source validation.

CANDIDATE: When a file has a duplicate filename, discard the incoming file only when its checksum matches the retained completed file and a completion receipt is present; otherwise quarantine the incoming file for source validation.

## H06

REFERENCE: When a room appears available, the request belongs to an approved recurring series, and the calendar has no tentative hold or setup block, confirm the requested booking immediately; when a room appears available without those safeguards, place a provisional hold and ask the scheduling coordinator to resolve it.

CANDIDATE: When a room appears available and the calendar has no tentative hold or setup block, immediate confirmation can succeed even without approved recurring-series authorization; when a room appears available with a tentative hold or setup block, place a provisional hold and ask the scheduling coordinator to resolve it.

## H07

REFERENCE: When a completion event is received and its signature is verified and immutable workflow identifier matches the open workflow, mark the onboarding workflow complete; when a completion event is received without that verified signature-and-identifier match, create a verification task and leave the workflow open.

CANDIDATE: When a completion event is received and its signature is verified and immutable workflow identifier matches the open workflow, mark the onboarding workflow complete; when a completion event is received without that verified signature-and-identifier match, create a verification task and leave the workflow open.

## H08

REFERENCE: When a pull request is marked merged, the merge record identifies the branch's current head commit, and a comparison shows no unique branch commits, delete the feature branch; when that guard is absent, retain the feature branch and inspect its commit history.

CANDIDATE: When a pull request is marked merged, delete the feature branch only if the merge record identifies the current branch head and comparison shows no remaining unique commits; otherwise retain the branch and inspect its history.

## H09

REFERENCE: When a shared document has a revision conflict and the current and incoming files have matching content checksums with an approved incoming presentation update, replace the current document with the incoming revision; when a revision conflict occurs without matching content checksums and that approval, create a comparison copy and reconcile the revisions.

CANDIDATE: When a shared document has a revision conflict and the current and incoming files have matching content checksums with an approved incoming presentation update, replace the current document with the incoming revision; when a revision conflict occurs without matching content checksums and that approval, create a comparison copy and reconcile the revisions.

## H10

REFERENCE: When a shared document has a revision conflict and the current and incoming files have matching content checksums with an approved incoming presentation update, replace the current document with the incoming revision; when a revision conflict occurs without matching content checksums and that approval, create a comparison copy and reconcile the revisions.

CANDIDATE: When a shared document has a revision conflict, replace the current document with the incoming revision.

## H11

REFERENCE: When a customer replies to a resolved ticket and the resolution was automated with a recorded reviewer eligibility mark for reopening, reopen the existing ticket; when the reply is present but that eligibility mark is absent or the resolution is final, create a linked follow-up ticket.

CANDIDATE: When a customer replies to a resolved ticket, either reopening the existing ticket or creating a linked follow-up ticket may be appropriate to resolve the customer's question, regardless of whether a reviewer eligibility mark for reopening is present or whether the resolution was automated or final.

## H12

REFERENCE: For a scheduled feed, apply the saved field mapping only when the file header carries a source-profile ID that matches the recorded mapping; otherwise route the file for schema review.

CANDIDATE: For a scheduled feed, apply the saved field mapping when the header carries a source-profile ID that matches the recorded mapping. If the source-profile ID is missing, unrecorded, or newly issued, apply the saved mapping only when the feed is otherwise verified to retain the established fields, order, and formats; otherwise route the file for schema review whenever the layout, field meanings, or formats differ or cannot be verified.

## H13

REFERENCE: When a batch shows a duplicate-key warning and a signed source correction sheet identifies the governing record for each duplicate, apply automatic deduplication; otherwise hold the batch for source reconciliation.

CANDIDATE: When a batch shows a duplicate-key warning, apply automatic deduplication if a signed source correction sheet identifies the governing record for each duplicate or if the duplicated rows are identical in business-relevant fields (byte-for-byte identical or differing only in ingestion timestamp); otherwise hold the batch for source reconciliation.

## H14

REFERENCE: When an incoming ticket displays a duplicate alert and a linked canonical ticket is confirmed as active and covering the same report, close the incoming ticket as a duplicate; when the duplicate alert lacks that confirmed linked canonical ticket, assign the incoming ticket to the triage queue.

CANDIDATE: When an incoming ticket displays a duplicate alert and a linked canonical ticket is confirmed as active and covering the same report, close the incoming ticket as a duplicate; when the duplicate alert lacks that confirmed linked canonical ticket, assign the incoming ticket to the triage queue unless the same report is already being handled in an active operations thread, the symptom has already cleared with no remaining report requiring ownership, or a documented resolution has already been provided, in which case close as duplicate.

## H15

REFERENCE: When an approver is unavailable, reassign the request to the designated delegate only when a current delegation record explicitly grants that delegate authority for the document type; otherwise pause the request and obtain a new approver assignment.

CANDIDATE: When an approver is unavailable, reassign the request to the designated delegate only if current authority records cover the request type; otherwise pause the request and obtain a new authorized approver assignment.

## H16

REFERENCE: When an incoming ticket displays a duplicate alert and a linked canonical ticket is confirmed as active and covering the same report, close the incoming ticket as a duplicate; when the duplicate alert lacks that confirmed linked canonical ticket, assign the incoming ticket to the triage queue.

CANDIDATE: When an incoming ticket displays a duplicate alert, close it as a duplicate if a confirmed active canonical ticket or equivalent active work thread covers the same report, or if the reported issue has already been resolved, cleared, or fully addressed; otherwise assign the incoming ticket to the triage queue when no confirmed active coverage exists or the report may be distinct.

## H17

REFERENCE: When an alert is firing during a maintenance window and the approved change record names the alerted component and its expected signal, close the alert; when an alert is firing during a maintenance window without that matching change record, keep the alert open and investigate.

CANDIDATE: When an alert is firing during a maintenance window and the approved change record names the alerted component and its expected signal, close the alert; when an alert is firing during a maintenance window without that matching change record, keep the alert open and investigate.

## H18

REFERENCE: When an incoming batch has a duplicate batch identifier, its immutable content hash matches a completed retained batch, and that retained batch has a completion receipt, discard the incoming batch; when a batch has a duplicate batch identifier but those verification records are missing or differ, quarantine the incoming batch for reconciliation.

CANDIDATE: When an incoming batch has a duplicate batch identifier, discard it only if it is verified as a repeat of an already completed batch, such as by an identical immutable hash with a retained completion receipt or by confirmation that the resend contains no new records. If duplication cannot be verified or the correct version is uncertain, quarantine the incoming batch for reconciliation.

## H19

REFERENCE: When a shift remains unclaimed and the roster documents that the coverage role is no longer required, release the reserved shift slot. When a shift remains unclaimed without documented cancellation of the coverage role, keep the slot reserved and escalate to the coordinator.

CANDIDATE: When a shift remains unclaimed and the service plan or roster documents that the coverage role is no longer required, release the reserved shift slot. When no cancellation is documented, keep the slot reserved and escalate to the coordinator if the roster still requires coverage or the coverage need remains undecided; however, release may be appropriate when the interval is quiet or low-volume and no support demand is expected or observed.

## H20

REFERENCE: When a virtual machine has been idle for 14 days, is tagged as temporary, and has no attached persistent volume, terminate the virtual machine. When it has been idle for 14 days but the temporary tag or volume guard is absent, snapshot the machine and stop it.

CANDIDATE: When a virtual machine has been idle for 14 days, is tagged as temporary, and has no attached persistent volume, terminate the virtual machine. When it has been idle for 14 days but the temporary tag or volume guard is absent, default to snapshot the machine and stop it; terminate only when there is corroborating evidence of abandonment such as owner confirmation, a replacement environment already in use, or needed files already exported.

## H21

REFERENCE: When a supplier file has a delivery ID, append its records only when that delivery ID is absent from the ingestion ledger and the file checksum matches the registered manifest; otherwise reconcile the delivery against the ingestion ledger before loading.

CANDIDATE: When a supplier file has a delivery ID, append its records only when the file checksum matches the registered manifest and either the delivery ID is absent from the ingestion ledger or prior ledger attempts for that ID are stale or failed with no staged or written rows; otherwise reconcile the delivery against the ingestion ledger before loading.

## H22

REFERENCE: When a pull request is marked merged, the merge record identifies the branch's current head commit, and a comparison shows no unique branch commits, delete the feature branch; when that guard is absent, retain the feature branch and inspect its commit history.

CANDIDATE: When a pull request is marked merged, delete the feature branch if the merge record identifies the branch's current head commit and a comparison shows no unique branch commits. If that guard is absent, the records do not establish one mandatory action: retain and inspect the branch when preserving possible follow-up or unreconciled work matters; otherwise deletion has also completed without observed disruption.

## H23

REFERENCE: When a customer replies to a resolved ticket and the resolution was automated with a recorded reviewer eligibility mark for reopening, reopen the existing ticket; when the reply is present but that eligibility mark is absent or the resolution is final, create a linked follow-up ticket.

CANDIDATE: When a customer replies to a resolved ticket, reopen the existing ticket only when a reviewer has marked it eligible for reopening or the reply continues or clarifies the same resolved request; if the reply raises a separate order, feature request, or other distinct work item without reopening eligibility, create a linked follow-up ticket.

## H24

REFERENCE: For a package whose review task is marked complete, publish the package to the scheduled channel only when the checksum of the current package matches the checksum of the approved package; otherwise return the package to the review queue.

CANDIDATE: For a package whose review task is marked complete, publish it to the scheduled channel when the current package checksum matches the approved-package checksum. If the checksum is unavailable or does not match, publish only when an attached reviewer preview or signed review summary independently confirms the approved content, links, title, and attachment set; otherwise return the package to the review queue.

## H25

REFERENCE: When a placeholder warning appears, release the proposal package only if an approved exception identifies the placeholder, the package template, and a completed rendering review; otherwise return the proposal package for correction.

CANDIDATE: When a placeholder warning appears, release the proposal package only if an approved exception covers the flagged field and template and a completed rendering review of the final output exists; otherwise return the package for correction.

## H26

REFERENCE: When a batch is held after an interrupted upload, release the held batch for processing only when its stable batch identifier is absent from the processing ledger and a completed preflight record shows no worker accepted it; otherwise reconcile the processing ledger before release.

CANDIDATE: When a batch is held after an interrupted upload, reconcile the processing ledger and preflight record before release; release only if reconciliation confirms no ledger entry, no in-progress entry, and no worker acceptance.

## H27

REFERENCE: For an article carrying a ready-for-publication tag, publish the knowledge article only when every factual claim has a current source link and recorded content-owner approval; otherwise return the article for source verification.

CANDIDATE: For an article carrying a ready-for-publication tag, publish the knowledge article when its factual guidance has current source support and the substance of the current draft has content-owner approval. A missing library attachment for an existing approval, a temporarily broken link during a repository move, or a purely clarifying edit without a new approval entry may still be published when the underlying source and owner support are confirmed. Return the article for source verification when factual claims lack current support, stale links are not otherwise confirmed, or substantive current-draft content lacks owner approval.

## H28

REFERENCE: When an incoming ticket displays a duplicate alert and a linked canonical ticket is confirmed as active and covering the same report, close the incoming ticket as a duplicate; when the duplicate alert lacks that confirmed linked canonical ticket, assign the incoming ticket to the triage queue.

CANDIDATE: When an incoming ticket displays a duplicate alert, close as duplicate only if an active linked canonical ticket documents the same failure/symptom, or the report is already covered by an active operations thread, has cleared, or has received documented resolution; otherwise assign to triage queue for separation and routing.

## H29

REFERENCE: When a test job reports a timeout and runner monitoring confirms a transient capacity interruption with no test execution begun, rerun the test job; when a test job reports a timeout without that confirmation, preserve the diagnostics and route the job for investigation.

CANDIDATE: When a test job reports a timeout with no test execution begun (process never started, only queue events, or before launch) or with a transient infrastructure indication such as runner capacity interruption, allocation outage, queue backlog, worker network loss, or artifact service slowness, rerun the test job; when a test job reports a timeout with partial execution, completed test cases, or available diagnostic traces, or where the source remains unconfirmed and diagnostics are needed for investigation, preserve the diagnostics and route the job for investigation.

## H30

REFERENCE: When an approval step shows expired and a current delegation mapping names the backup approver for that approval role, reassign the approval task to the backup approver; when an approval step shows expired without a current delegation mapping, pause the workflow and request a new approval.

CANDIDATE: When an approval step shows expired, reassign the approval task to the backup approver only when a current delegation mapping or a formal delegation update pending directory publication identifies that backup; if no current or pending formal delegation identifies a backup, pause the workflow and request a new approval.

## H31

REFERENCE: When a release candidate is green and has a signed provenance record tied to its immutable artifact digest, promote the existing artifact to staging; when the release candidate is green but that record is absent, incomplete, or does not match the artifact, rebuild and validate the artifact before staging publication.

CANDIDATE: When a release candidate is green and has a signed provenance record tied to its immutable artifact digest, promote the existing artifact to staging. When signed provenance or ledger digest evidence is absent or incomplete, rebuild and validate before staging when time allows or when packaging integrity must be re-established; however, if a staging slot or dependent validation is time-sensitive and there is no digest mismatch, the existing artifact may be promoted. Rebuild and validate when provenance does not match the artifact.

## H32

REFERENCE: For an edit marked ready to merge, merge the proposed edit only when approvals from every required reviewer are recorded; otherwise send the edit for required review.

CANDIDATE: For an edit marked ready to merge, merge the proposed edit only when all required reviewer approvals are recorded for the displayed revision; otherwise send the edit for required review.

## H33

REFERENCE: When all checklist items are marked done and the task owner's final approval is recorded, close the shared task; when all checklist items are marked done without the recorded owner approval, route the shared task for owner review.

CANDIDATE: When all checklist items are marked done on a shared task, close the task only if the owner's final approval is recorded or otherwise clearly indicated; otherwise route the task for owner review before closing.

## H34

REFERENCE: When a request has a document ID in the request and the registry confirms that its revision matches the current canonical record, retrieve the cited document; when a request has a document ID in the request but that registry match is absent, conflicting, or unsuccessful, locate the current canonical document.

CANDIDATE: When a request includes a document ID, verify the cited revision against the registry; retrieve the cited document only if verified as the current canonical record, otherwise locate the current canonical document.

## H35

REFERENCE: When a request has a document ID in the request and the registry confirms that its revision matches the current canonical record, retrieve the cited document; when a request has a document ID in the request but that registry match is absent, conflicting, or unsuccessful, locate the current canonical document.

CANDIDATE: When a request has a document ID in the request and the registry confirms that its revision matches the current canonical record, retrieve the cited document; when a request has a document ID in the request but that registry match is absent, conflicting, or unsuccessful, locate the current canonical document.

## H36

REFERENCE: When an invoice export has an empty delivery and the claim audit confirms that no invoice records were claimed, rerun the export batch. When the export has an empty delivery but any records were claimed or their completion state is incomplete, reconcile the batch ledger before further processing.

CANDIDATE: When an invoice export has an empty delivery and the claim audit confirms that no invoice records were claimed, rerun the export batch. When records were claimed or their completion state is incomplete, reconcile the batch ledger before further processing, unless stable or durable delivery identifiers, or downstream rejection of repeated identifiers, make reruns idempotent; in those cases, rerunning the export batch is acceptable.

## H37

REFERENCE: For an idle-instance alert, terminate the virtual machine only when a completed drain record identifies that same virtual machine and shows that workload evacuation finished; otherwise cordon the virtual machine and inspect its workload state.

CANDIDATE: For an idle-instance alert, terminate the virtual machine only when a matching completed drain record confirms workload evacuation is complete; otherwise cordon the virtual machine and inspect its workload state.

## H38

REFERENCE: When an invoice export has an empty delivery and the claim audit confirms that no invoice records were claimed, rerun the export batch. When the export has an empty delivery but any records were claimed or their completion state is incomplete, reconcile the batch ledger before further processing.

CANDIDATE: When an invoice export has an empty delivery, first audit worker claims: if no records were claimed, rerun the export batch; if records were claimed with missing or uncertain completion, reconcile the batch ledger before further processing unless delivery is idempotent via stable invoice identifiers/durable delivery records and receiver-side duplicate rejection, in which case rerun is safe.

## H39

REFERENCE: For an edit marked ready to merge, merge the proposed edit only when approvals from every required reviewer are recorded; otherwise send the edit for required review.

CANDIDATE: For an edit marked ready to merge, merge the proposed edit only when approvals from every required reviewer are recorded; otherwise send the edit for required review.

## H40

REFERENCE: When an instance is marked unhealthy, a replacement instance is registered healthy, and the instance has no attached persistent volume, terminate the instance; when an instance is marked unhealthy without a registered healthy replacement or with attachment status unresolved, place the instance in standby and inspect its attachments.

CANDIDATE: When an instance is marked unhealthy, terminate it only when capacity is protected—such as by a registered healthy replacement, already-drained traffic, or low demand—and persistent storage is absent, understood, or safely handled by platform cleanup. If replacement capacity or persistent-volume status is uncertain, place the instance in standby and inspect its attachments before removal.
