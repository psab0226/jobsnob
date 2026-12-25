# Optional schedules

Cloud browser mode: the inbox persists confirmed alerts in the private database; **Check due notifications** refreshes due alerts on demand. No unattended scheduler or push transport is built into the cloud worker. Host reminders require separate consent and confirmed delivery; if the host cannot authenticate and read the current cloud revision, use a reminder to open the dashboard rather than a live digest.

Ask whether to paste jobs, run searches on demand, schedule intake, or combine these. Start with no running tasks. Ask for target markets, time zone, cadence, budget, notification preferences and specific permissions. Verify every selected job in the host after installation, including folder, source access, last success and next run. Use the selected scheduler only after checking platforms/Hosts.md and its runtime requirements. A browser login in chat may be unavailable to a scheduled session. Never promise unattended access without a test.

**Known host limitation (1.2.0):** A scheduled one-time ChatGPT QA task was created but no timed execution or delivery was recorded after its due time. Run now offered inline execution, not timed delivery. Keep this path unverified until actual scheduled execution and delivery are observed. If blocked, report the limit and offer on-demand/manual intake; never silently switch schedulers, pause unrelated tasks, or claim a scheduled run succeeded.

## Reuse external discovery first

**Discovery setup (optional):** First ask whether the applicant already has a job-search agent, alert stream, CSV/JSON export or feed. Reuse authorized outputs instead of duplicating discovery. Confirm format, source, freshness, scope, coverage and a sample; map records to the existing intake contract and deduplicate against the one tracker. A feed provides leads, not proof of a full JD, eligibility, independent review or submission. If no workflow exists, offer manual intake, provider alerts, periodic searches or a hybrid. Guide the user to configure alerts on their chosen platform, or select a supported periodic search if they prefer not to use alerts. LinkedIn remains a separate explicit opt-in to the existing integration. Do not repeatedly prompt manual-only users. Separate read, stage and schedule permissions; verify an actual scheduled run and delivery before reporting autonomous intake ready. Never change provider settings or take external actions without appropriate authorization.

For an existing agent delivering CSV, JSON, email or another supported feed, schedule only authorized intake/processing if needed, not another discovery task. An attached file alone does not establish recurring access. If delivery cannot be tested, offer on-demand import or a separately approved reminder. For new workflows suggest a six-hour alert check, daily board/employer search and optional weekly exploratory search; adjust for platform capabilities, budget and applicant preferences. Do not enable any cadence automatically.

**Optional application-outcome email tracking:** Separately ask whether the applicant wants to connect the mailbox(es) used for applications to detect receipts, rejections, interviews and other explicit outcomes. This is independent of discovery, including manual-only and LinkedIn-off users. Default off; do not repeatedly prompt a decline. Remind the applicant they can use a supported email connector or sign in themselves via the ChatGPT/Claude browser where available; verify this host can actually read the approved mailbox. If opted in, verify the authorized mailbox and read-only access, test a scoped application-related sample, and ask separately before scheduling or allowing tracker writes. Match an explicit outcome to a confirmed submitted attempt using employer, requisition/role, application evidence and date; ambiguous, unmatched, automated acknowledgments and missing mail are never rejections. Deduplicate by stable message ID, retain source and dated evidence, stage for confirmation unless a separate scoped outcome-write permission exists, and verify readback. Do not send, delete, move or mark email read, or change settings. If access or scheduled delivery fails, report it and offer manual forwarding or pasted evidence.

A separately approved outcome-mail task checks only application-related evidence, reconciles exact submitted attempts and reports ambiguous candidates for review. Treat a genuinely empty read differently from denied or incomplete access. Do not start a second outcome task if an existing authorized agent already supplies verified email receipts.

## Shared instructions for every task

Use this folder only. Read guide/Core.md and the relevant current guides and live settings on each run. Run health and check. Follow current source permissions, usage reservations, screening, approvals, notifications and receipt rules. Stop when disabled. Recheck changed inputs only. Use the same tracker and one orchestrator for writes. No external application, outreach, account settings changes or automatic approval. Report new holds with the reason and next check. Never clear notifications for the owner. Honor the chosen digest timing and quiet hours for routine alerts. For a blocked feature, record the precise limit and skip dependent work. Never mark untested access successful. Do not copy scoring weights, base names or dated exceptions into schedules.

## Choose tasks individually

| Task | Suggested starting point | Scope |
|---|---|---|
| Reconcile saved jobs | Hourly when enabled | Check new manual saves and missed imports. Use the saved-list procedure below. No discovery. |
| Watch a chosen site | Hourly while needed | Test live availability and notify on recovery once. Never infer recovery from search snippets. |
| Discover jobs | Every six hours | Alerts, recommendations, company pages or selected websites. Deduplicate, evaluate and stage only authorized results. |
| Refresh the tracker | Daily after discovery | Merge pending leads, verified receipts and corrections, update relevant eligibility and outcomes, preserve previous work. |
| Verify dashboard and backup | After refresh | Check counts, current revision, recent outcomes and checkpoint. Report failures. |
| Review quality | Weekly | Advisory only. Flag repeated effort, missing evidence or unnecessary review rounds. |
| Industry search | Weekly | Research a selected field or employer list. Return sources and provisional assessments. |
| Mobility search | Weekly if useful | Check the owner's chosen markets and sponsorship paths using official evidence. Do not infer eligibility. |
| Refresh résumé guidance | Monthly due check | Check enabled market keys in guide/Markets.md. Search only when due, refresh identical guidance, stage changes for review and flag unavailable evidence. |

## Source responsibilities

Discovery owns new alerts and recommendations. Separate read-only research from any permission to stage data locally. For read-only searches report findings and stop. For authorized local collection write uniquely named JSON lead files to Private/Packets/Leads and let one refresh process import them using guide/Sources.md. If a provider Save is explicitly authorized, check the current database, fully assess first, verify Save, then immediately track the verified result and reuse that assessment. If already saved, verify the tracker anyway. Never sweep or remove Saved listings during discovery. Supply provisional findings for the refresh if a task cannot write. Refresh merges deltas, checks job IDs and eligibility, and never repeats a verified review unless inputs changed.

Saved reconciliation compares actual visible IDs at the start and end. Handle new and changed listings first, then a bounded batch of unfinished work. Do a full comparison on the first successful scan each local day, after interrupted coverage or when a boundary changes unexpectedly. Otherwise stop at the last verified boundary. Never invent hidden records or repeatedly rescan an unchanged unexplained count gap. Preserve per-source checkpoints and protect prior applications. Never make LinkedIn checks for an owner who disabled that integration.

Check closure against the exact official listing and look for another active application route. A broken page or missing result never establishes closure. Retain open or uncertain listings. Only with an explicit, scoped permission for removals may a Saved task remove a confirmed closed or personally rejected, unsubmitted listing. Check Applied and duplicate history first. Never touch an application or uncertain listing. Verify the result and log source ID, date and reason. Keep unresolved cases for a later evidence check. A scheduled task never applies or marks a job Applied.

## References

See platforms/Hosts.md for the host checklist.


## Required discovery-to-dashboard delivery

For every scheduled search or intake, follow [Discovery → tracker delivery](Discovery_Tracker_Delivery.md). Report exactly **Saved and verified**, **Staged, not saved**, **Blocked, not saved**, or **No qualifying openings**. A job mentioned in a task result does not appear in a dashboard automatically. Check an authorized receiving refresh actually obtained each private batch, and verify the live write receipt, revision and readback before claiming delivery. If a scheduled task lacks authenticated tracker access, it must not infer that another task can see its findings or silently create another tracker. No user-specific job data goes into public GitHub.
