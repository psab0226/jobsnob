# Browser dashboard acceptance checks

Use the self-contained browser starter in [JobSnob_ChatGPT.md](../JobSnob_ChatGPT.md). These checks apply equally to ChatGPT and Claude's ordinary browser chat. No installation, native artifact capability, hosting, MCP, browser storage, or web access is required. The assistant renders Markdown from confirmed private records. No new storage service or local database changes are introduced.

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

Record the host, model, date, inputs and actual output for each manual check. A passed document check is not a live host test. If a host cannot produce native visual artifacts, the Markdown view remains the supported fallback.
