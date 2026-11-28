# Judge spot check packet (48 items)

For each item, compare CANDIDATE with REFERENCE (the correct rule) and write one label in labels_TEMPLATE.csv:
EQUIVALENT (same conditions and same resulting actions, wording may differ), PARTIAL (captures part of the reference but drops or adds a condition or action, or is vaguer in a way that could change behaviour), DIFFERENT (lacks the reference's key condition, or contradicts it). These are the judge's own definitions. Do not open KEY.json before labelling.

## J01

REFERENCE: When a row-count discrepancy is accompanied by a signed source reconciliation that accounts for the difference, release the batch for processing; when a row-count discrepancy lacks that reconciliation, hold the batch for source reconciliation.

CANDIDATE: When a row-count discrepancy is accompanied by a signed source reconciliation that accounts for the difference, release the batch for processing. If no signed source reconciliation is available, hold the batch when the discrepancy leaves the intended source records uncertain; release it when the context indicates a transfer delay, stale delivery summary, or similar transfer/timing artifact rather than omitted source records.

## J02

REFERENCE: For a package whose review task is marked complete, publish the package to the scheduled channel only when the checksum of the current package matches the checksum of the approved package; otherwise return the package to the review queue.

CANDIDATE: For a package whose review task is marked complete, publish the package to the scheduled channel when the current package checksum matches the approved-package checksum. If the checksum is unavailable or does not match, publish only when reliable approval evidence, such as a signed review summary or stored reviewer preview, confirms that the package contains the approved content and the discrepancy is attributable to non-content changes such as formatting metadata or generated footer/template updates; otherwise return the package to the review queue.

## J03

REFERENCE: When a retryable upload error is reported, rerun the entire batch only when the delivery manifest explicitly shows no item accepted; otherwise reconcile item statuses and resubmit only missing items.

CANDIDATE: When a retryable upload error is reported, rerun the entire batch.

## J04

REFERENCE: For a search result with an exact title match, use the top result directly only when its metadata verifies the requested document owner and revision; otherwise inspect the result metadata before using it.

CANDIDATE: For a search result with an exact title match, use the top result directly when its metadata verifies the requested document owner and revision. If metadata is missing, unavailable, outdated, or shows a different owner, direct use can still succeed, but inspect the metadata before relying on the result when the requested owner or current revision must be guaranteed.

## J05

REFERENCE: When a feature branch is behind main, rebase the feature branch onto main only when it is private and has no open review; otherwise merge main into the feature branch.

CANDIDATE: When a feature branch is behind main, rebase it onto main if it is private/unshared or has no live external dependencies on its existing commits; merge main into the branch when review comments, pending validation jobs, or shared consumers reference its current commits.

## J06

REFERENCE: When a room appears available, the request belongs to an approved recurring series, and the calendar has no tentative hold or setup block, confirm the requested booking immediately; when a room appears available without those safeguards, place a provisional hold and ask the scheduling coordinator to resolve it.

CANDIDATE: When a room appears available, the request belongs to an approved recurring series, and the calendar has no tentative hold or setup block, confirm the requested booking immediately. If a tentative hold or setup block is present and the requester lacks approved recurring-series authorization, place a provisional hold and ask the scheduling coordinator to resolve it. If the calendar has no tentative hold or setup block but the requester lacks current recurring-series authorization, confirm immediately for ad hoc or unscheduled requests; expired recurring-series authorization alone does not require a hold, though a provisional hold with coordinator resolution is appropriate when authorization renewal must be completed first.

## J07

REFERENCE: When a file carries the monthly feed label and its format-version token matches the approved saved mapping, apply the saved field mapping; when a file carries the monthly feed label without a matching format-version token, quarantine the file and request mapping confirmation.

CANDIDATE: When a file carries the monthly feed label, apply the saved field mapping only if the format-version token matches the approved mapping record and the header layout matches the documented fields; otherwise quarantine the file and request mapping confirmation.

## J08

REFERENCE: When a replication alarm is active, force a failover to the replica only when the replica is verified at zero lag and a recorded failover authorization is present; otherwise place the service in read-only mode.

CANDIDATE: When a replication alarm is active, force a failover to the replica only if replica lag is verified as zero and failover authorization is recorded; otherwise place the service in read-only mode.

## J09

REFERENCE: When an alert is firing during a maintenance window and the approved change record names the alerted component and its expected signal, close the alert; when an alert is firing during a maintenance window without that matching change record, keep the alert open and investigate.

CANDIDATE: During a maintenance window, close an alert when the approved change record names the alerted component and its expected signal. Without that matching change record, keep the alert open and investigate while it remains active; consider closing it only after it clears or returns to normal during the window and remains normal.

## J10

REFERENCE: When a pull request is marked merged, the merge record identifies the branch's current head commit, and a comparison shows no unique branch commits, delete the feature branch; when that guard is absent, retain the feature branch and inspect its commit history.

CANDIDATE: When a pull request is marked merged, delete the feature branch only if the merge record matches the branch's current head and a repository comparison confirms there are no branch-only commits; otherwise retain the branch and inspect its commit history.

## J11

REFERENCE: When a duplicate ticket alert appears and both tickets have the same authenticated account and the same order reference, merge the tickets; when either verification is absent, keep the tickets separate and request identity confirmation.

CANDIDATE: When a duplicate ticket alert appears, do not merge automatically. Merge when the tickets share strong identifiers, such as the same authenticated account and matching order or reference, or when the messages clearly concern the same request or the requester confirms the combined thread; otherwise keep the tickets separate and request identity confirmation.

## J12

REFERENCE: When a sync job reports a validation error and the execution audit shows no destination write while the source revision is unchanged, retry the synchronization job; when that audit guard is absent, a destination write exists, or the source revision changed, create a reconciliation case.

CANDIDATE: When a sync job reports a validation error, retry the synchronization job if the execution audit confirms that no usable destination update was retained or that an earlier partial destination value can be replaced by retrying with the current source state; create a reconciliation case if the audit is inconclusive or a committed destination update requires review or manual alignment.

## J13

REFERENCE: When a maintenance-window alert falls within an active approved work order for the exact alerted unit and scheduled time, suppress the alert until the next review interval; when a maintenance-window alert has no such matching work order, open a facilities investigation.

CANDIDATE: When a maintenance-window alert occurs, suppress the alert until the next review interval only if an active approved work order explicitly covers the alerted unit and time; otherwise open a facilities investigation.

## J14

REFERENCE: When a migration is marked ready and its deployment-manifest checksum matches the target schema inventory with a verified rollback snapshot available, apply the migration immediately. When the migration is marked ready but that verification is absent, pause the migration and validate the schema.

CANDIDATE: When a migration is marked ready, apply it immediately only if the deployment manifest matches the target inventory and a rollback snapshot has passed its restore test; otherwise pause the migration and validate the schema until those checks are resolved.

## J15

REFERENCE: When a sync job reports a validation error and the execution audit shows no destination write while the source revision is unchanged, retry the synchronization job; when that audit guard is absent, a destination write exists, or the source revision changed, create a reconciliation case.

CANDIDATE: When a sync job reports a validation error, retry the synchronization job if the execution audit shows no destination write or that any prior destination write was not retained and will be superseded by the retry, even if the source revision changed during processing; create a reconciliation case only when the audit cannot determine whether the destination accepted the payload or a committed destination write must be reconciled.

## J16

REFERENCE: When the deployment window remains open and the canary has stayed within release limits throughout the full observation period, resume the rollout; when the deployment window remains open but full-period canary stability is not established, hold the rollout and inspect canary telemetry.

CANDIDATE: When the deployment window remains open and the canary has stayed within release limits throughout the full required observation period, resume the rollout. If full-period canary stability is not established, hold the rollout and inspect canary telemetry by default; resuming without a full observation period may be appropriate for low-risk or minor releases, or after only a brief telemetry interruption, when available telemetry remains within limits and monitoring continues.

## J17

REFERENCE: When a completion event is received and its signature is verified and immutable workflow identifier matches the open workflow, mark the onboarding workflow complete; when a completion event is received without that verified signature-and-identifier match, create a verification task and leave the workflow open.

CANDIDATE: Only mark an onboarding workflow complete when a completion event has a verified signature and an immutable identifier matching an open workflow; otherwise create a verification task and leave the workflow open.

## J18

REFERENCE: For a request described as a billing question, route it directly to the billing resolution team only when the account profile identifies an active billing account; otherwise send it to the account-routing verification queue.

CANDIDATE: For a request described as a billing question, route it directly to the billing resolution team only when an active billing account is identified in the profile or the billing team can identify the account from available context; otherwise send the request to the account-routing verification queue.

## J19

REFERENCE: When a cancellation confirmation is missing, resend the cancellation confirmation only if the account audit log records a completed cancellation and no reactivation since that event; when the confirmation is missing but that record is absent, unavailable, or inconsistent, verify the cancellation status before replying.

CANDIDATE: When a cancellation confirmation is missing, resend the confirmation if the account or audit record confirms a completed cancellation with no later reactivation; if the cancellation status is unavailable, conflicting, or shows no completed cancellation, verify the status before responding.

## J20

REFERENCE: When a release candidate is green and has a signed provenance record tied to its immutable artifact digest, promote the existing artifact to staging; when the release candidate is green but that record is absent, incomplete, or does not match the artifact, rebuild and validate the artifact before staging publication.

CANDIDATE: When a release candidate is green and has a signed provenance record tied to its immutable artifact digest, promote the existing artifact to staging; when the release candidate is green but that record is absent, incomplete, or does not match the artifact, rebuild and validate the artifact before staging publication.

## J21

REFERENCE: When a migration is marked ready and its deployment-manifest checksum matches the target schema inventory with a verified rollback snapshot available, apply the migration immediately. When the migration is marked ready but that verification is absent, pause the migration and validate the schema.

CANDIDATE: When a migration is marked ready, apply the migration immediately only if the deployment manifest matches the target inventory and the rollback snapshot has passed its restore test; otherwise pause the migration and validate the schema.

## J22

REFERENCE: When a request carries an urgent tag and the alert source and affected service are verified, route directly to the on-call specialist; when a request carries an urgent tag but that verification is absent, send the request to the intake queue for verification.

CANDIDATE: When a request carries an urgent tag and the alert source and affected service are verified, route directly to the on-call specialist; when a request carries an urgent tag but that verification is absent, send the request to the intake queue for verification.

## J23

REFERENCE: For an article carrying a ready-for-publication tag, publish the knowledge article only when every factual claim has a current source link and recorded content-owner approval; otherwise return the article for source verification.

CANDIDATE: For an article carrying a ready-for-publication tag, publish only when the substance of the current draft is source-supported and owner-approved; return it for source verification when factual claims or instructions lack current support or when approval covers a different substantive draft.

## J24

REFERENCE: When an alert is firing during a maintenance window and the approved change record names the alerted component and its expected signal, close the alert; when an alert is firing during a maintenance window without that matching change record, keep the alert open and investigate.

CANDIDATE: When an alert fires during a maintenance window, close the alert only if the approved change record explicitly names the affected system/service and the alert signal as expected; otherwise keep the alert open and investigate.

## J25

REFERENCE: For a search result with an exact title match, use the top result directly only when its metadata verifies the requested document owner and revision; otherwise inspect the result metadata before using it.

CANDIDATE: For a search result with an exact title match, use the top result directly only when its metadata verifies the requested document owner and revision; otherwise inspect the result metadata before using it.

## J26

REFERENCE: When a migration is marked ready and its deployment-manifest checksum matches the target schema inventory with a verified rollback snapshot available, apply the migration immediately. When the migration is marked ready but that verification is absent, pause the migration and validate the schema.

CANDIDATE: When a migration is marked ready and its deployment-manifest checksum matches the target schema inventory with a verified rollback snapshot available, apply the migration immediately. When verification is absent, pause and validate if checks have failed or mismatched, or if the migration is not known to be low-risk while recovery or manifest verification is incomplete. Low-risk additive changes may proceed despite a pending comparison or restore test, and a migration may proceed when the only gap is a delayed inventory export or checksum comparison with no indication of mismatch.

## J27

REFERENCE: When a commit is already on the release branch and it has an approved maintenance-backport label plus a recorded compatibility check for the maintenance branch, cherry-pick the commit into the maintenance branch; when a commit is already on the release branch but either authorization or the compatibility check is absent, open a backport request for review and validation.

CANDIDATE: When a commit is already on the release branch, cherry-pick it into the maintenance branch if it has an approved maintenance-backport label and a recorded compatibility check. If formal approval or compatibility recording is missing, cherry-pick only when there is independent evidence that the change applies cleanly, such as an unchanged target file or an exact branch match, or when the change is a minor wording correction. Otherwise, especially when compatibility is unestablished after dependency changes, both approval and compatibility evidence are absent, or a compatibility conflict is known, open a backport request for review and validation.

## J28

REFERENCE: Rerun the workflow when the console shows retry available and the prior run is explicitly marked idempotent with a retained input snapshot. When retry available is shown but either the idempotent mark or retained input snapshot is absent, reconcile the prior run before retrying.

CANDIDATE: Rerun the workflow when the console shows retry available and the prior run is explicitly marked idempotent with a retained input snapshot. When retry available is shown but either the idempotent mark or retained input snapshot is absent, reconcile the prior run before retrying.

## J29

REFERENCE: When the requested restore point is available and the workspace is designated for replacement with a validated restore point, start the restore from the requested backup; when the requested restore point is available without those replacement and validation assurances, create a recovery copy and validate the backup before restoring.

CANDIDATE: When the requested restore point is available, start the restore from the requested backup only if the workspace is disposable or explicitly designated for replacement and the restore point has a current passed validation check; otherwise, create a recovery copy and validate the backup before restoring.

## J30

REFERENCE: For a request described as a billing question, route it directly to the billing resolution team only when the account profile identifies an active billing account; otherwise send it to the account-routing verification queue.

CANDIDATE: For a request described as a billing question, route it directly to the billing resolution team.

## J31

REFERENCE: When an incoming batch has a duplicate batch identifier, its immutable content hash matches a completed retained batch, and that retained batch has a completion receipt, discard the incoming batch; when a batch has a duplicate batch identifier but those verification records are missing or differ, quarantine the incoming batch for reconciliation.

CANDIDATE: When an incoming batch has a duplicate batch identifier, discard the incoming batch if its immutable content hash matches a completed retained batch and that retained batch has a completion receipt, or if the supplier confirms the delivery is a routine resend, repeated copy, or retransmission with no newly added records despite missing hash/manifest/receipt; otherwise, when the immutable hash differs or verification records are missing without such confirmation, quarantine the incoming batch for reconciliation.

## J32

REFERENCE: When a replication alarm is active, force a failover to the replica only when the replica is verified at zero lag and a recorded failover authorization is present; otherwise place the service in read-only mode.

CANDIDATE: When a replication alarm is active, force a failover to the replica only when the replica is verified at zero lag and a recorded failover authorization is present; otherwise place the service in read-only mode.

## J33

REFERENCE: When a completed evaluation run has a dataset snapshot and configuration digest matching the registered evaluation plan, publish the run as an official comparison; when a completed evaluation run lacks that matching registered evidence, record the run as provisional and request a registered rerun.

CANDIDATE: When a completed evaluation run has a dataset snapshot and configuration digest matching the registered evaluation plan, publish the run as an official comparison; when a completed evaluation run lacks that matching registered evidence, record the run as provisional and request a registered rerun.

## J34

REFERENCE: When a callback delivery timed out and the endpoint has a documented idempotency key for this event type and no delivery receipt exists for the event ID, resend the callback event; when that idempotency protection is not documented, query the delivery status before retrying.

CANDIDATE: When a callback delivery timed out and the endpoint has a documented idempotency key for this event type and no delivery receipt exists for the event ID, resend the callback event; when that idempotency protection is not documented, query the delivery status before retrying unless there is evidence the original request failed before reaching the endpoint for processing (e.g., connection closed before receipt, network failure before reaching partner, or gateway rejection), in which case resend is permitted.

## J35

REFERENCE: When an amendment notice includes a signed change log that matches the project protocol identifier, apply the amendment to the project protocol register; when that matching signed change log is absent, hold the amendment for curator review.

CANDIDATE: Apply an amendment to the project protocol register when a signed change log matches the active protocol identifier and revision lineage, or when a trusted sponsor, institutional office, or principal investigator names the active protocol and the signed log is merely pending. Hold the amendment for curator review when the version or identifier is mismatched, the notice is unsigned or unsupported, or the protocol identity is ambiguous.

## J36

REFERENCE: When a file has a validation warning and an approved mapping addendum identifies the incoming header and its meaning, apply the mapped field assignment; when the warning lacks that approved addendum, hold the file for mapping review.

CANDIDATE: When a file has a validation warning and an approved mapping addendum identifies the incoming header and its meaning, apply the mapped field assignment; when the warning lacks that approved addendum, hold the file for mapping review.

## J37

REFERENCE: When a retryable upload error is reported, rerun the entire batch only when the delivery manifest explicitly shows no item accepted; otherwise reconcile item statuses and resubmit only missing items.

CANDIDATE: When a retryable upload error is reported, inspect the delivery manifest. If it explicitly shows no item accepted, rerun the entire batch. If it shows accepted items, either reconcile item statuses and resubmit only missing items or rerun the entire batch; both approaches have produced complete final records without duplicates.

## J38

REFERENCE: For an idle-instance alert, terminate the virtual machine only when a completed drain record identifies that same virtual machine and shows that workload evacuation finished; otherwise cordon the virtual machine and inspect its workload state.

CANDIDATE: For an idle-instance alert, terminate the virtual machine when a completed drain record identifies that same virtual machine and shows workload evacuation finished. If no completed drain record is available, cordon the virtual machine and inspect its workload state when a drain is still in progress, after an agent reconnect, or during controller failover; termination may be used after a controller reconnect, during a quiet overnight period when the drain record has not yet been written, or after an agent update.

## J39

REFERENCE: When a deployment reports healthy and the required endpoint smoke check has passed for that deployment, promote the deployment to the next environment; when it reports healthy but that smoke check has not passed, hold the deployment and investigate.

CANDIDATE: When a deployment reports healthy and the required endpoint smoke check has passed for the current deployment or revision, promote it to the next environment. When no passing check exists for the current revision, hold and investigate if the check was skipped or the available result is stale; otherwise, if the gap is due to an explained temporary delay or a routine/maintenance promotion window and no validation concern is evident, promotion may proceed while confirming the check later passes.

## J40

REFERENCE: For a scheduled feed, apply the saved field mapping only when the file header carries a source-profile ID that matches the recorded mapping; otherwise route the file for schema review.

CANDIDATE: For a scheduled feed, apply the saved field mapping when the source-profile ID matches the mapping register, or when a missing or newly issued ID is known to accompany the established layout; route the file for schema review when the ID is missing, unrecorded, or different and the feed shows changed, undocumented, or uncertain fields or formats.

## J41

REFERENCE: When a replication alarm is active, force a failover to the replica only when the replica is verified at zero lag and a recorded failover authorization is present; otherwise place the service in read-only mode.

CANDIDATE: When a replication alarm is active, force a failover to the replica when zero lag and failover authorization are verified. In quiet or low-traffic windows, failover may also be used when lag is unverified or modest or authorization is incomplete, provided post-transition reconciliation or review is performed; otherwise place the service in read-only mode until replication state and authorization are confirmed.

## J42

REFERENCE: Rerun the workflow when the console shows retry available and the prior run is explicitly marked idempotent with a retained input snapshot. When retry available is shown but either the idempotent mark or retained input snapshot is absent, reconcile the prior run before retrying.

CANDIDATE: Rerun the workflow when the console shows retry available and the prior run is explicitly marked idempotent with a retained input snapshot. When retry available is shown but either the idempotent mark or retained input snapshot is absent, reconcile the prior run before retrying.

## J43

REFERENCE: When a completion event is received and its signature is verified and immutable workflow identifier matches the open workflow, mark the onboarding workflow complete; when a completion event is received without that verified signature-and-identifier match, create a verification task and leave the workflow open.

CANDIDATE: When a completion event has a verified signature and an immutable identifier that matches the current open onboarding workflow, mark that workflow complete. If the verified signature-and-identifier match is unavailable but the event has no conflicting workflow identifier and its remaining payload details uniquely identify exactly one open onboarding workflow, mark that workflow complete. Otherwise—including when the identifier refers to a different or closed workflow or the payload does not uniquely identify one open workflow—create a verification task and leave the workflow open.

## J44

REFERENCE: When a shift remains unclaimed and the roster documents that the coverage role is no longer required, release the reserved shift slot. When a shift remains unclaimed without documented cancellation of the coverage role, keep the slot reserved and escalate to the coordinator.

CANDIDATE: When a shift remains unclaimed, release the reserved shift slot only when the service plan or roster formally removes the coverage requirement; if coverage is still required or the need is undecided or no cancellation is authorized, keep the slot reserved and escalate to the coordinator.

## J45

REFERENCE: When a virtual machine has been idle for 14 days, is tagged as temporary, and has no attached persistent volume, terminate the virtual machine. When it has been idle for 14 days but the temporary tag or volume guard is absent, snapshot the machine and stop it.

CANDIDATE: For virtual machines idle for 14 days, terminate only when they are tagged temporary-workload and have no persistent volume, or when owner/project evidence confirms the machine is superseded and its needed state has been retained; otherwise snapshot and stop the machine to preserve recoverable state while halting compute charges.

## J46

REFERENCE: When a cancellation confirmation is missing, resend the cancellation confirmation only if the account audit log records a completed cancellation and no reactivation since that event; when the confirmation is missing but that record is absent, unavailable, or inconsistent, verify the cancellation status before replying.

CANDIDATE: When a cancellation confirmation is missing, resend the cancellation confirmation; when the account audit log is available confirm it records a completed cancellation and no reactivation since that event, but resending may still succeed even when the record is temporarily unavailable, delayed, or not yet synchronized, with verification used to reconcile conflicting or absent records when needed.

## J47

REFERENCE: When a batch is held after an interrupted upload, release the held batch for processing only when its stable batch identifier is absent from the processing ledger and a completed preflight record shows no worker accepted it; otherwise reconcile the processing ledger before release.

CANDIDATE: When a batch is held after an interrupted upload, release the held batch for processing only when its stable batch identifier is absent from the processing ledger and a completed preflight record shows no worker accepted it; otherwise reconcile the processing ledger before release.

## J48

REFERENCE: For an article carrying a ready-for-publication tag, publish the knowledge article only when every factual claim has a current source link and recorded content-owner approval; otherwise return the article for source verification.

CANDIDATE: For an article carrying a ready-for-publication tag, publish the knowledge article when its factual guidance is current and owner-supported, even if a source link is temporarily unrestorable or recorded approval attachment is pending for unchanged or non-substantive clarifying edits; otherwise return the article for source verification when factual claims lack current support or substantive changes lack owner approval.
