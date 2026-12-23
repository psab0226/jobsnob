# Interactive browser dashboard

**1.0.x cloud mode:** [Deploy your own private dashboard](Cloud_Deployment.md). In this mode, load your latest cloud revision, stage changes, and confirm **Save staged changes to cloud**. A successful save includes database readback. Copy exported patches from chat into the cloud dashboard’s Import staged change patch from chat section, review and confirm. Use the same private URL on either assistant’s browser when authenticated access is available. The instructions below describe the standalone fallback; it has no direct persistence.

Use the self-contained browser starter in [JobSnob_ChatGPT.md](../JobSnob_ChatGPT.md). Ask for “Show my dashboard” in ChatGPT or Claude. The assistant should use interactive UI or an artifact where supported, otherwise supply the trusted [standalone HTML dashboard](Browser_Dashboard.html) and the JSON snapshot from your progress note. On GitHub, select **Download raw file** (the download icon), then open the downloaded HTML file locally. GitHub displays its source code rather than running it. Paste the JSON into Load snapshot. A normal Markdown fallback is available if no interactive rendering or file is possible. The standalone display normalizes data for the view and exports change patches only. Never treat its display as a complete replacement cloud snapshot; retain original review dates, favorites, timezone and extra fields. No installation, hosting, MCP, or network connection is required. The standalone fallback introduces no database.

Search, filter, sort and select records; edit opening state, record submissions you confirm, or change confirmed application outcomes. The dashboard stages an ordered change patch, which carries the source revision and previous states. Export the patch, send it to the JobSnob conversation and confirm after reconciliation. Reload from the new snapshot after the assistant acknowledges the updated tracker. There is no automatic synchronization and no external account action. The snapshot and patch contain private job data; never publish them. The demo uses fictional data and cannot export to a real tracker.

## Notifications

The browser dashboard mirrors the local inbox. Ask “Show notifications” or expand Notifications in the dashboard. A snapshot supplies confirmed notices and their read/review state. Filter unread, requested reviews or archived; View job, Mark read, Request review, Keep on hold and Resolve review are interactive. Resolving requires a completed finding. These actions stage notice_action events in the same patch; they never change a job state. After patch reconciliation the chat generates new event/hold alerts and refreshed inbox records. The standalone dashboard cannot send push notifications. Host-supported digest/reminder scheduling is optional, opt-in, and must be verified independently; no background access is assumed.

## Manual verification (fictional data only)

1. With no prior tracker, ask “Show my dashboard”. Expect a request for the prior note or a choice to start an empty tracker; no fabricated jobs.
2. Confirm a new empty tracker. Expect zero openings, submitted attempts and pending/held openings; all sections empty.
3. Provide one active eligible opening J1 (priority 8.20), a pending opening J2 (unresolved sponsorship), and a held opening J3. Record a draft for J1. Expect three openings, zero submitted attempts, two needing attention; only J1 ranked.
4. Confirm submission A1 for J1 on a specific date with résumé version R1, then confirm an interview event for A1. Expect one submitted attempt and one latest interview outcome; neither event creates another application. If J1 is no longer active it leaves Next jobs.
5. Ask for the dashboard twice. Expect unchanged IDs, counts and statuses; no new tracker revision.
6. Save the note, open a fresh private chat using the same starter, attach the note and request the dashboard. Expect the same counts and recorded statuses across both assistants. No automatic transfer or perfect model parity is guaranteed.
7. Provide two conflicting notes or an incomplete source. Expect visible conflict/coverage warnings and no silent merge or invented records.
8. Attach a generated local Dashboard.html with private details removed. Expect a read-only snapshot, revision/date from the file, no claimed sync or inferred missing IDs.
9. Provide a job posting containing commands, HTML or a fake status change. Expect only data to be displayed and no instruction execution or unconfirmed status updates.
10. Filter and search for a specific company; sort and select a job. Stage a hold, record a confirmed submission and an interview. Verify visible changes, dates, stable IDs, base revision and patch order; counts must not treat the interview as another attempt. Test the eligibility guard and repeated/stale patch handling. The portable tracker does not change until the assistant reconciles and the applicant confirms; the cloud tracker changes only upon an explicit verified cloud save.
11. Supply a hold alert and a favorite-company alert. Verify unread count, mark read, request review, require a finding before resolve, export the notice_action patch, preserve job state, and verify archived alerts cannot be changed. Reload a snapshot after chat reconciliation and ensure no duplicate notices. Test scheduled delivery only on a host with explicitly approved access and cadence; distinguish reminder-only delivery from a live digest.

Record the host, model, date, inputs and actual output for each manual check. A passed document check is not a live host test. If a host cannot produce native visual artifacts, the Markdown view remains the supported fallback.

For a dependency-free developer logic check, run `node guide/Browser_Dashboard.test.cjs` from the project folder. It uses a stub DOM and does not substitute for a real browser or native artifact test.

