# JobSnob

## Find the **right** next job!

*Not just the next job.*

Your AI job-search companion for **ChatGPT and Claude**. Choose better opportunities, make a stronger case and keep every application in view.

**The goal is not more applications. It’s better decisions.**

[Read the HTML overview](https://htmlpreview.github.io/?https://github.com/psab0226/jobsnob/blob/main/JobSnob_Overview.html) · [Download HTML](JobSnob_Overview.html) · [Start in chat](JobSnob_ChatGPT.md) · [User guide](User_Guide.md)

The HTML overview is self-contained. Its online preview uses HTMLPreview; alternatively, open the HTML file on GitHub, select **Download raw file**, then open it locally.

## The best résumé match isn't always the best career move.

Imagine moving from delivery into product ownership. A job that fits your past may not take you where you want to go. JobSnob separates experience fit from career direction, so you can choose with intent.

![Illustrative opportunity map: Product Manager (8/10 experience, 9/10 career) review first; Product Operations (7/10 experience, 8/10 career) review next; Delivery Lead (9/10 experience, 5/10 career) hold.](guide/assets/opportunity-map.png)

**Example:** Product Manager (8/10 experience, 9/10 career) comes before Delivery Lead (9/10 experience, 5/10 career). Product Operations (7/10 experience, 8/10 career) is next.

*Illustrative scores and decisions. Actual ranking also considers eligibility, hiring feasibility, pay and urgency.* [Explore personal shortlisting](guide/Shortlist.md).

## Make every application count

- **Choose.** Compare opportunities against your goals, evidence and dealbreakers.
- **Tailor.** Reuse your confirmed project stories and writing rules. Build a stronger résumé without inventing achievements.
- **Track.** See your ranked openings, application statuses, follow-ups and notifications in an interactive dashboard.

**One real story. A stronger case.** A vague résumé bullet like “Helped prioritize product features” becomes “Used feedback from 12 customer interviews to prioritize bulk imports over a dashboard redesign,” when those details are confirmed. Fictional example.

You choose what to pursue. JobSnob never treats approval of a résumé as permission to submit an application.

## Updates

JobSnob checks the latest stable release when you start or resume a workspace (where supported). If an update is available it links the exact release notes; your profile and tracker remain unchanged until you approve an upgrade. [Latest release notes](https://github.com/psab0226/jobsnob/releases/latest) · [Update guide](guide/Release_Updates.md)

## Initialize your workspace

Start with [new or returning user setup](guide/Initialization.md). Restore your own verified private profile and existing tracker, or complete the questionnaire/conversational flow. Your confirmed JobSnob preferences stay authoritative. Reuse an existing job-search agent, CSV/JSON export or feed before setting up new discovery. Otherwise choose manual postings, job alerts, periodic searches or both. LinkedIn is optional; if chosen, sign in yourself and configure alerts for its read-only alerts, recommendations and Saved Jobs workflow.

**Optional application-outcome tracking:** connect your application mailbox through a supported email connector or sign in through the ChatGPT/Claude browser where available. JobSnob verifies the selected access before enabling rejection and other outcome tracking. Manual users need neither email nor LinkedIn. Automated discovery or outcome tracking requires separately approved, successfully tested schedules. [Sources](guide/Sources.md) · [Schedules](guide/Schedules.md)

For a fresh ChatGPT project, paste [project instructions](JobSnob_Project_Instructions.md) into Project settings, attach the version-matched chat starter and questionnaire, and start a new conversation. Check actual host capabilities; portable notes are available if live storage is unavailable.

## Get started with one job

1. Open the [chat starter](JobSnob_ChatGPT.md). Copy its contents or download the raw file.
2. Paste or attach it in a new private conversation in [ChatGPT](https://chatgpt.com/) or [Claude](https://claude.ai/).
3. Paste a full job description and send:

> Help me decide whether to apply. Ask about my goals and one relevant project. Show my strongest match, my biggest gap and one résumé bullet I can back up. Don't apply for me.

That's enough for a first job review. You don't need LinkedIn, a server or a database to try it.

## Your job search, organized

| Ask JobSnob | What you get |
| --- | --- |
| “Set up my profile.” | Goals, hard limits, and project evidence |
| “Shortlist five jobs.” | A reading order, reasons and close misses |
| “Tailor my résumé.” | A draft tied to confirmed experience |
| “Show my dashboard.” | Ranked openings, application history, notifications and staged status edits |
| “What should I do next?” | Priorities, follow-ups and unresolved decisions |
| “Save progress.” | A portable note you can carry into your next chat |

### Choose how to keep your progress

| Mode | Best for | How it works |
| --- | --- | --- |
| Browser chat | Trying JobSnob immediately | Use a native inline dashboard where supported, or the standalone HTML fallback. Save a progress note; confirm staged changes in chat. |
| Private cloud tracker | Persistent browser tracking | Deploy one authenticated owner-only dashboard and database per applicant. Confirm changes in the Site or import reviewed chat patches. |
| Local tools | Batch review and PDF résumé generation | Run the project with Codex or Claude Code and a private SQLite profile. No server required. |

- [Browser dashboard demo and instructions](guide/Browser_Dashboard.md) · [Standalone HTML](guide/Browser_Dashboard.html) — click **Download raw file**, then open the downloaded file locally in your browser.
- [Private cloud deployment](guide/Cloud_Deployment.md) — requires eligible ChatGPT Sites access, even for Claude-primary users.
- [Storage and model handoff](guide/Storage.md) · [Switch assistants without losing context](guide/Handoff.md)

**Important:** native inline dashboards are not live databases. Use the latest note or cloud snapshot when switching assistants; updates do not synchronize automatically. The tracker includes an unread notification inbox, but automatic push delivery is not included. Optional host schedules require separate setup and verification. Local browser hosting is planned for a later release.

## Known limitations (3)

1. **ChatGPT project-only memory:** In live acceptance testing, ChatGPT reported that cloud Work is unavailable in projects using project-only memory. Full private cloud provisioning passed in a fresh private project with default memory and explicit data boundaries. Check the actual tools in the current conversation; if unavailable, offer a private portable note or local workflow where supported, with the applicant's confirmation. Never change memory settings, silently switch storage, or claim live connectivity.
2. **LinkedIn Saved count:** The provider badge may include drafts and hidden or flagged postings that cannot be enumerated. Reconcile accessible IDs and report partial coverage; do not invent missing entries or advance the complete-source checkpoint.
3. **Host scheduler dispatch and delivery:** In v1.2.0 QA, a one-time ChatGPT task was successfully configured but no timed execution or delivery was recorded. Run now offered an inline execution instead. Verify an actual run and delivery before enabling unattended workflows; otherwise use on-demand/manual intake. Live LinkedIn and email provider acceptance tests are separately pending, not known provider defects.

## Optional: run locally with Codex or Claude Code

For batch shortlisting, SQLite persistence and locally checked PDF résumés:

1. [Download the latest stable release](https://github.com/psab0226/jobsnob/releases/latest) and extract the project ZIP into a private folder. Requires Python 3.10+ and SQLite 3.38+.
2. Open the folder containing `setup.py`. Ask Codex to read [AGENTS.md](AGENTS.md), or Claude Code to read [CLAUDE.md](CLAUDE.md).
3. Say: **“Set up JobSnob for me. Guide me through my first job review.”**

Already using JobSnob? Follow the [upgrade guide](guide/Upgrade.md) or [restore a verified snapshot](guide/Storage.md) before setup. Use one active local writer at a time.

Try the offline phrase-scan demo with fictional data:

```sh
python -B tools/shortlist.py --demo > demo.html
```

Open `demo.html`. Review the fifth pick and the close misses. [Bring up to 1,000 full postings from CSV or JSON](guide/Shortlist.md).

## Learn more

- [Full walkthrough and troubleshooting](User_Guide.md)
- [Optional private onboarding questionnaire](JobSnob_Onboarding.html) — download the raw HTML and open it locally.
- [Project stories and evidence](guide/Stories.md) · [Résumé editing examples](guide/Editorial.md)
- [Optional reminders and schedules](guide/Schedules.md) · [Optional LinkedIn reconciliation](guide/LinkedIn.md)
- [Release test suite](guide/Release_QA.md) · [Release history](https://github.com/psab0226/jobsnob/releases) · [Current release notes](RELEASE_NOTES_1.2.0.md) · [Previous stable release notes](RELEASE_NOTES_1.1.0.md) · [Presentation QA](guide/QA_1.0.2.md) · [1.0.0 release acceptance](guide/QA_1.0.0.md)

Keep personal data, completed questionnaires, working folders and snapshots out of GitHub. Share only the public project link.

## Credits

The shortlist adapts name matching and weighted scoring from [AI Job Search](https://github.com/ai-job-search-dev/ai-job-search) by Mads Lorentzen and contributors. [Career Ops](https://github.com/career-ops-hq/career-ops) inspired the separate quick pass; [Job Agent](https://github.com/kevin-2023-code/job-agent) inspired separate confidence and blockers. [Exact sources, changes and MIT license](guide/THIRD_PARTY.md).

### Does a shortlist automatically reach my dashboard?

**Only when your actual tracker connection and intake have been verified.** JobSnob separates discovery from storage. A job found in chat is not automatically persisted. Each discovery run reports **Saved and verified**, **Staged, not saved**, or **Blocked, not saved**. An assistant without authenticated access can still give you a reviewable shortlist; it must not claim to have synced it. Existing trackers are reused, not silently migrated or duplicated. See [Discovery → tracker delivery](guide/Discovery_Tracker_Delivery.md) for the handoff, privacy controls and tests. Automatic cross-chat or scheduled synchronization must pass an actual owner-scoped delivery and readback test before it is called ready.

### Automated discovery import readiness

A new discovery importer is being validated in [PR #1](https://github.com/psab0226/jobsnob/pull/1). The code can save reviewed discoveries to the same verified private cloud tracker and provide per-job results, but **automatic scheduled delivery is not a supported claim until real host authentication and timed readback pass**. Isolated browser regression and live Sites testing are separate. See [the acceptance plan](guide/Automated_Discovery_QA.md) and [draft release notes](RELEASE_NOTES_DISCOVERY_QA_DRAFT.md). No change to a user's private tracker occurs merely by opening a release or reading a shortlist.
