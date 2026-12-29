# JobSnob

## Find the **right** next job.
*Not just the next job.*

JobSnob is a reusable **ChatGPT or Claude job-search project**, not a hosted SaaS. It helps a candidate discover worthwhile jobs, assess company and salary, make decisions on a dashboard, tailor a truthful résumé, review the application, and track what happened.

**[Start here: simple project instructions](JobSnob_Simple_Start.md)** · [Detailed chat workflow](JobSnob_ChatGPT.md) · [User guide](User_Guide.md) · [View overview on GitHub](JobSnob_Overview.md) · [Download standalone HTML](https://github.com/psab0226/jobsnob/raw/refs/heads/main/JobSnob_Overview.html)

**All three HTML files are standalone and work offline.** On GitHub, open a file and select **Download raw file** (download icon), then open the downloaded `.html` in Chrome, Safari, Firefox or Edge. Do **not** open HTMLPreview or expect GitHub's source-code viewer to render interactive HTML. The HTML needs no website, account or server to open. The dashboard changes remain local until exported.

- [Visual overview (HTML)](JobSnob_Overview.html)
- [Optional onboarding worksheet (HTML)](JobSnob_Onboarding.html)
- [Interactive dashboard (HTML)](guide/Browser_Dashboard.html)

If a browser displays source code, save the file with a `.html` extension and open that saved file. The GitHub-rendered [text overview](JobSnob_Overview.md) is an alternative when downloads are unavailable.

### Why JobSnob instead of another job-search tool?

If you mainly want a job board, autofill or a synchronized application tracker, dedicated tools such as Simplify or self-hosted JobOps may be a better fit. JobSnob is designed for a different question: **is this job worth pursuing for my particular career?** It separates proven qualification from career direction, makes trade-offs visible, and learns (with approval) from why you actually pass on opportunities. It uses the assistant you already have and your own evidence rather than requiring a new service.

No separate JobSnob fee; your AI provider's plan, usage limits, tools and optional external services determine availability and cost. There is no claim that JobSnob produces better hiring outcomes without a real comparison.

### What it does

[End-to-end workflow map](JobSnob_Overview.html#workflow-map) · [Text diagram](guide/End_to_End_Workflow.md) · [1.2.3 candidate notes](RELEASE_NOTES_1.2.3.md)

The managed path uses 20 ordered validation gates. Discovery remains available as provisional where capabilities are missing; only the applicant can approve content or transmission.

1. **Understand the candidate.** Restore their private history or ask only missing questions about experience, goals, pay, location, visas, work-life balance and dealbreakers.
2. **Find opportunities.** Reuse authorized alerts, Saved Jobs, existing automated selections and external feeds. If none exist, offer employer searches or help set up optional alerts/tasks.
3. **Screen and compare.** Review the full JD, exact employer requisition, hard requirements, company traction, salary (base/equity/bonus), team/work-life evidence and competing priorities. Don't invent unknown facts.
4. **Make a decision.** Show a simple dashboard and let the user choose Interested, More Research, Hold, Pass or Applied. Keep exact role identities and prior decisions.
5. **Prepare a strong application.** Research the hiring team/company, tailor from verified experience, use the dedicated research-eligibility agent and separate independent JD reviewer, ask clarifying questions, present company/pay research before motivation, obtain an independent application reviewer PASS, approve exact content, verify the PDF and separately approve the form preview. Never apply or message anyone without specific approval.
6. **Track outcomes (optional Gmail).** Match receipts, rejections and interviews to the exact application; otherwise accept a user-reported outcome.
7. **Learn from choices.** A job the **user passes on** produces a preference signal for a proposed JD rule. An **employer rejection** is only application history, not a blacklist.

### How to use it with a friend

Create a **private** ChatGPT or Claude project, add [JobSnob_Simple_Start.md](JobSnob_Simple_Start.md) as its instructions, and start with a résumé or a job description. The friend uses **their own** accounts and documents—never the author's profile or job history. A basic job review works with no hosting, installation or login beyond the chosen assistant.

For advanced workflows, add [JobSnob_ChatGPT.md](JobSnob_ChatGPT.md) and follow the [user guide](User_Guide.md). For local persistence with Codex or Claude Code, use [AGENTS.md](AGENTS.md) or [CLAUDE.md](CLAUDE.md) and a single private SQLite tracker outside this repository.

### Where progress lives

| Mode | Persistence | Requirement |
| --- | --- | --- |
| **ChatGPT or Claude project** | One private current progress JSON (with optional human-readable summary) | User retains the export. **No automatic database synchronization across chats or assistants.** |
| **Local Codex or Claude Code** | One SQLite tracker, verified reads and writes | User grants the assistant access to the same private local folder. |

Use [the worked fictional example](Examples/Applicant_Journey.md) to try the workflow before using real data. The dashboard opens a private JSON file and **Save progress** downloads one portable file with decisions; attach it to your private project or keep it locally.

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


[End-to-end workflow and feedback loops](guide/End_to_End_Workflow.md)

**Mandatory managed applications:** Follow the [application gate contract](guide/Application_Gates.md) before each handoff, including sourcing presentation before motivation, clarifications before writer dispatch, independent PASS, exact content approval, PDF verification, exact transmission approval, and receipt/readback. If validator or independent reviewer is unavailable, stop managed application work rather than treating a checklist or provisional result as verified. Existing historical/manual outcome reporting stays separate.

**Research handoff for managed applications:** use the named read-only research-eligibility agent for eligibility before independent JD review and company/pay evidence before presenting research to the applicant. Distinct dispatches, exact input digests and evidence are mandatory; see [application gates](guide/Application_Gates.md). Missing research capability or unresolved hard eligibility blocks managed application work, not provisional discovery.

**Approved Pass learning:** follow [the validated feedback contract](guide/Preference_Feedback.md). Confirm exact candidate Pass events (not employer outcomes), propose a rule from distinct reasons, require exact applicant approval, and bind current approved rules and one finding per rule to every verified JD review. No silent policy or scoring-weight changes.
