# Why JobSnob works this way

The original system runs in ChatGPT. The local starter preserves its working rules and uses a local SQLite database. The reasons below explain the practical trade-offs behind each choice. The examples are fictional.

## The original architecture

| Part | Responsibility | What it can change |
|---|---|---|
| Project instructions | Give every conversation the same workflow and approval rules. | Rules change only when the owner decides. |
| Private career files | Keep the approved long résumés, verified examples and document versions. | New evidence can be proposed. Only the owner approves a new base version. |
| Main conversation | Checks the latest state, compares jobs, asks questions and coordinates handoffs. | Records verified changes through the same private service used by the dashboard. |
| Writer, reviewer and PDF tool | Draft, challenge and render the same application. | Work on the draft only. Each receives just what it needs. |
| Private service and live database | Keep one history of openings, scores, approvals, documents, attempts and outcomes. | Check each update against the current version, save a backup and return a receipt. |
| Dashboard and scheduled checks | Display the queue and work from the same records as the main chat. | Any authorized update goes through the service. A separate spreadsheet never overrides the live record. |

### Follow one change

Suppose you applied for opening 42. Later you report a rejection in another chat. That chat finds the same opening and application, adds a dated outcome, checks that it was saved and verifies the dashboard. The original application still exists. A job search tomorrow can explain why opening 42 is absent while still recommending opening 57 at the same company.

## Decisions in the original system

| Decision | Why we made it | Cost or safeguard |
|---|---|---|
| **1. Keep one live history.** Treat dashboards as views. | A correction in one chat can disappear if another chat relies on an older list. | Check the current version before acting. Pause if the live service cannot be verified. |
| **2. Check versions and receipts.** Give each change a unique request ID. | Two chats may update the same job. A timeout can hide a successful save. | Reload after a conflict. Check for the existing receipt before retrying. Verify the changed record and dashboard. |
| **3. Separate a job, an application and an outcome.** | The same job can appear on two sites. A rejection does not erase the application, and a new email address does not make a job new. | Match the employer and opening ID first. Hold uncertain duplicates for review. |
| **4. Freeze what was sent.** Keep the original posting, scores, evidence, answers, approvals and exact file versions together for each attempt. | Job descriptions change. A new résumé cannot explain what a recruiter saw last month. | Preserve a private copy at submission. Add corrections later without rewriting the original. |
| **5. Use different starting résumés with one set of facts.** The original uses product and technical program management versions. | Each type of role calls for a different emphasis. A strong example from another role may still matter. | Keep versions independent. Always start from an approved original, then check evidence from the whole career. |
| **6. Ask three different questions.** How well do I match? How well does the draft show it? Is this worth my time? | A weak draft can hide strong experience. A strong match can still be a poor career move. | Explain the evidence and missing facts. Keep writing quality out of job rankings. |
| **7. Check eligibility before ranking.** Use separate queues for markets with different constraints. | A good score cannot resolve a missing work permit. A favorite company can still have a poor match. | Hold unresolved mandatory conditions. Keep favorites visible without giving extra points. |
| **8. Separate the writer and the reviewer.** | A writer may repeat its own mistaken assumption. A fresh reader can catch a team result presented as individual work. | Give the reviewer the job, facts and exact draft without the writer’s verdict. Record fixes and review again. |
| **9. Separate the words from the layout.** | Character counts miss line breaks and clipped dates. Fitting a page should never change an approved claim. | Measure the actual lines, then inspect the PDF and compare its text and links with the approved draft. |
| **10. Require two approvals.** | Approving a résumé says nothing about a salary answer, a consent box or the employer receiving it. | Show the exact outgoing package. A changed answer, file or destination requires a new decision. |
| **11. Learn across applications.** | One specialized job can distort a résumé. Repeated, useful changes offer better evidence. | Count distinct applications per role family, review every five and ask before changing an original. |
| **12. Measure the process separately.** | Repeated corrections and review rounds reveal friction even before hiring outcomes arrive. | Log actual reviews and fixes. The original includes a ten-application model trial. Missing usage data stays unknown. |


## How the local version preserves the design

| Original choice | Local implementation | Why it differs |
|---|---|---|
| Owner-only hosted service | One local SQLite database with transactional writes, a revision number, receipts, integrity checks and automatic backup before each update | Works without buying server infrastructure. Only sessions using this same folder see the shared state. Local file permissions protect access. |
| Dashboard backed by the live service | A local HTML view refreshed by the database tool | No sign-in or server needed. Refresh the browser to see changes. Edits go through the conversation. |
| Independent writing and review | Three project-scoped roles requiring read-only access and separate assignments | The active session uses its own models. The original model identities and reasoning settings do not transfer. |
| Market-based layouts and optional legacy format | Adapted original layout script, fonts, digest validation and synthetic PDF tests | The new owner supplies the name, verified history and contact links. The original applicant’s sample documents stay private. |
| Scheduled research and reconciliation | Optional local scheduling recipes with explicit connection and permission checks | The new account needs its own access. Desktop tasks depend on the computer being awake and the app being open. |
| Private career library | Local versioned originals, one shared inventory and a review history | Prevents accidental reuse of another person’s credentials, documents, examples or decisions. |
| Communication and employer portals | Browser or connector actions only with applicable access and exact approval | If a website or connection is unavailable, show the package for manual use. Never claim an external result without confirmation. |

The local version uses the original data model with adaptations for arbitrary résumé families, owner-local timestamps and portable document paths. One applicant-specific duplicate exception was removed. The original regional and scoring defaults can be reviewed during onboarding. The original private online service, account sessions, model trial results and personal records are excluded.

## Notification update

**Make every hold visible.** A job can disappear from a shortlist when a duplicate check or employer limit takes effect. The same transaction now saves an inbox entry for each affected opening and the conversation explains the reason. A separate alert becomes due on the review date. Requesting a review flags the issue for investigation. The decision to release a hold still requires evidence or the owner’s instruction.

**Keep evidence separate from alerts.** A confirmed career fact belongs in the Master Experience Inventory, shared across all role families. Use that fact to revisit affected matches. A notification records what happened to an opening. Reading an alert never confirms experience, alters an application or authorizes sending.

**Keep the existing database.** Alerts use the preferences table and existing transaction receipts. A read-only summary appears in Dashboard.html. The optional interactive view runs for 30 minutes on this computer. It records decisions through the same checked update path. Ask the assistant to open it again if the session expires.

## Why review the job from two hiring perspectives?

A recruiter may find the required qualifications immediately while a manager still needs proof that the applicant delivered a result. We keep these judgments separate so the writer can fix a buried example and the applicant can prepare for a real gap. The job posting determines the requirements. Public evidence guides emphasis only.

For each role, the assistant first looks for a verified assignment to this opening. A person who reposted the job may have no role in hiring. Without confirmation, the assistant describes a comparable role at the same company anonymously and explains the limits of the comparison. If even that evidence is unavailable, it uses the posting alone. It never contacts anyone. These are simulated recommendations. They do not change ranking weights or approve a submission.

### A fictional example

A training coordinator posting requires workshop delivery and asks for evidence of impact. The résumé says “Led six onboarding workshops.” The recruiter might advance the applicant because workshop delivery is clear. The manager might be uncertain because the effect is missing. A useful interview question would be “How did you know the new hires could work independently?” If the applicant has no measurement, the writer keeps the verified workshop count and leaves the outcome open.


## Public release 5 decisions

| Decision | Reason | Check |
|---|---|---|
| Configure one private profile and version changes | Shared upgrades must leave the applicant’s choices intact | Upgrade a copy and compare records before retiring the old installation |
| Normalize postings before screening | Job sources can change while the same requisition persists | Test one duplicate and one new job after each switch |
| Store the scoring weights on every assessment | A change of goals must not rewrite historical scores | Preview changes and reassess affected open roles |
| Separate blind JD review from résumé review | Eligibility and drafting are distinct decisions | Compare every factor and preserve both ratings |
| Research guidance for each country and profession | Hiring conventions differ across markets and change over time | Keep dated sources, a proposed difference and explicit adoption |
| Reserve usage before research | Extensive searches and review loops can consume a limited plan | Stop when a configured ceiling is reached or a required cost cannot be estimated |
| Overlap independent work | A long research step need not block an independent check | Join findings before ranking and keep one writer to the tracker |
