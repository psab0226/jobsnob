# JobSnob

## Find the **right** next job.
*Not just the next job.*

JobSnob is a reusable **ChatGPT or Claude job-search project**, not a hosted SaaS. It helps a candidate discover worthwhile jobs, assess company and salary, make decisions on a dashboard, tailor a truthful résumé, review the application, and track what happened.

**[Start here: simple project instructions](JobSnob_Simple_Start.md)** · [Detailed chat workflow](JobSnob_ChatGPT.md) · [User guide](User_Guide.md) · [View overview on GitHub](JobSnob_Overview.md) · [Download standalone HTML](https://github.com/psab0226/jobsnob/raw/refs/heads/main/JobSnob_Overview.html)

The standalone HTML overview is designed to be **downloaded and opened locally in a browser**. GitHub's file viewer shows HTML source, and third-party preview websites may be unavailable. Use the Markdown overview above to read everything directly on GitHub.

### What it does

1. **Understand the candidate.** Restore their private history or ask only missing questions about experience, goals, pay, location, visas, work-life balance and dealbreakers.
2. **Find opportunities.** Reuse authorized alerts, Saved Jobs, existing automated selections and external feeds. If none exist, offer employer searches or help set up optional alerts/tasks.
3. **Screen and compare.** Review the full JD, exact employer requisition, hard requirements, company traction, salary (base/equity/bonus), team/work-life evidence and competing priorities. Don't invent unknown facts.
4. **Make a decision.** Show a simple dashboard and let the user choose Interested, More Research, Hold, Pass or Applied. Keep exact role identities and prior decisions.
5. **Prepare a strong application.** Research the hiring team/company, tailor from verified experience, use a genuinely independent reviewer where available, and preview the PDF and form. Never apply or message anyone without specific approval.
6. **Track outcomes (optional Gmail).** Match receipts, rejections and interviews to the exact application; otherwise accept a user-reported outcome.
7. **Learn from choices.** A job the **user passes on** produces a preference signal for a proposed JD rule. An **employer rejection** is only application history, not a blacklist.

### How to use it with a friend

Create a **private** ChatGPT or Claude project, add [JobSnob_Simple_Start.md](JobSnob_Simple_Start.md) as its instructions, and start with a résumé or a job description. The friend uses **their own** accounts and documents—never the author's profile or job history. A basic job review works with no hosting, installation or login beyond the chosen assistant.

For advanced workflows, add [JobSnob_ChatGPT.md](JobSnob_ChatGPT.md) and follow the [user guide](User_Guide.md). For local persistence with Codex or Claude Code, use [AGENTS.md](AGENTS.md) or [CLAUDE.md](CLAUDE.md) and a single private SQLite tracker outside this repository.

### Where progress lives

| Mode | Persistence | Requirement |
| --- | --- | --- |
| **ChatGPT or Claude project** | Private dated progress note and exportable dashboard snapshot | User retains the export. **No automatic database synchronization across chats or assistants.** |
| **Local Codex or Claude Code** | One SQLite tracker, verified reads and writes | User grants the assistant access to the same private local folder. |

A dashboard displayed in chat is **not** proof of a database write. Every workflow explicitly says **Saved and verified**, **Exported, not synced**, or **Not saved**. Scheduling is optional and needs a verified run plus a storage handoff before claiming jobs appear in a dashboard.

### Start locally (optional)

Use the latest stable [GitHub release](https://github.com/psab0226/jobsnob/releases/latest), Python 3.10+ and SQLite 3.38+. Extract the clean release, read [AGENTS.md](AGENTS.md) for Codex or [CLAUDE.md](CLAUDE.md) for Claude Code, and run the setup command for that host. Private records live outside Git. Do not upload them to this public repository.

### Safety and limits

- Never apply, contact anyone, modify an account, save to LinkedIn or change settings without approval for that exact action.
- Gmail, LinkedIn, scheduled searches and independent reviewers are **capability- and permission-dependent**. Report what's unavailable without blocking basic search.
- Keep application rejections and user-declined roles distinct. Do not automatically exclude employers after rejection.
- Use actual source evidence for hiring claims and compensation. Clearly label unverified eligibility, salary, hours and sponsorship.
- A second assistant or device cannot see a private local tracker merely because this public repository is attached.

### Documentation

[Simple workflow](guide/Simple_Project_Workflow.md) · [Local storage](guide/Storage.md) · [Job sourcing](guide/Sources.md) · [Screening](guide/Screening.md) · [Scheduling](guide/Schedules.md) · [Dashboard and export](guide/Browser_Dashboard.md) · [Local release QA](guide/Release_QA.md) · [Release history](https://github.com/psab0226/jobsnob/releases)

**Historical release notes** describe capabilities of their own versions; those notes are preserved for upgrade/rollback history. This simplified project does not ship the old optional cloud worker or Sites deployment.
