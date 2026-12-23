# JobSnob 7 verification

Synthetic tests covered both host setup paths, host switching, v6 upgrade, a populated application history round trip, local file snapshots, stale writers, damage detection and a loopback hosted database with reader and writer roles. Run python3 tools/test_storage.py in addition to setup.py. The MCP protocol was exercised locally. Live AI reviewer sessions, remote TLS deployment and actual Drive or OneDrive sync remain unverified.

## Historical v5 checks

The package was exercised in disposable local folders with fictional applicants and openings. No real accounts, employers or applications were used.

| Scenario | Verified behavior |
|---|---|
| Install with no hidden .claude folder | Default setup restores both sets of agent definitions and PDF instructions. The tracker starts empty. |
| Repeat setup and upgrade | Private settings and a saved job survive. The older public release upgrades in a separate folder, preserving sample application snapshots, score values and the original database. |
| New applicant without LinkedIn | Manual intake, flexible A4 and Letter layouts, two pages, no contact details and optional contact links work. |
| Website change | One opening retains alternate links. Disabled and read-only sources cannot stage changes. A new description removes stale ranking. |
| Ranking calibration | Custom weights change priority, the old score stays intact and the independent review stays separate. A missing review or unresolved mandatory item blocks promotion. |
| Local guidance | First use is due for review. Approved overrides affect one market. Unapproved changes leave the current layout intact. |
| Records and approvals | Stale updates, invalid writes, duplicate receipts, holds, application history, approvals, submission snapshots and backup checks were exercised. |
| Notifications | Tested review, due dates, resolution, duplicates, status changes, history, dashboard and the temporary local inbox. |
| Limits | Checked cumulative reservations, blocked calls and unknown or exceeded costs. |
| Questionnaire | Tested navigation, default choices, editing and Markdown generation with a JavaScript harness. The two-page PDF was rendered and inspected. |
| Package | Checked archive contents, internal references, examples, agent copies and absence of private tracker files and original applicant identifiers. |

## Checks to do in the new owner’s environment

These local tests cannot establish account access, agent runtime availability, accurate live website extraction, actual employer requirements, subscription charges or unattended scheduling. The questionnaire logic was tested without an interactive browser. No real portal was accessed during the synthetic tests. The assistant must check capabilities before declaring them ready. A PDF test checks the supplied layouts and font, not every language or template a user may supply.

## Reproduce locally

Run setup.py with the project interpreter. The synthetic regression tests create disposable trackers separately from the owner's database. To repeat individual checks use tools/test_install.py, tools/test_notices.py, tools/test_portable.py, tools/test_pdf.py and tools/test_flexible.py. To try an upgrade, follow guide/Upgrade.md with an independent copy of an earlier public installation. Never run example records against a real tracker.

## What's new

This release updates the previous public kit to the portable workflow based on revision 62. Personal models, private dashboards, prior applications, website sessions, account credentials and active task schedules are excluded. The guided setup uses a personal configuration, a shared career inventory, independent JD review, flexible scoring, switchable ingestion, local-market résumé guidance, usage limits and upgrade checks. The calibrated one-page format remains available as an option.
