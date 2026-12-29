# JobSnob — user guide

JobSnob is a reusable ChatGPT or Claude project for choosing better opportunities, building stronger applications and learning from the decisions you make. It is not a hosted job board.

## Start in a private project

1. Open the [simple project starter](JobSnob_Simple_Start.md) and add it as instructions to a new private ChatGPT or Claude project.
2. Tell it your target work and locations, and share a résumé or job posting. If you have previous JobSnob progress, restore that first.
3. Choose job sources. Existing alerts and searches can be reused; if there are none, JobSnob suggests employer searches or optional alerts and explains how to configure them.
4. Ask to **shortlist jobs**. It checks complete descriptions, eligibility, company evidence, compensation, travel and fit. Unknowns stay unknown.
5. Ask for a **dashboard**. Review, hold, pass or pursue each opportunity. Your reasons for passing inform proposed screening rules.
6. For a role you want, request company and hiring-team research and a tailored résumé. A managed application requires the named eligibility/research agent, independent JD review, material clarifications, research presented before motivation, a separate writer and independent reviewer, exact content approval, verified PDF and separate exact submission approval. Missing capabilities block managed preparation; provisional research and genuinely manual applications remain available.
7. Optionally connect Gmail for receipts, interviews and employer rejections. This does not change your preferences automatically.

## Open the visual HTML files

The [visual overview](JobSnob_Overview.html), [optional onboarding worksheet](JobSnob_Onboarding.html) and [interactive dashboard](guide/Browser_Dashboard.html) are self-contained HTML. To view any of them: open the file on GitHub, select **Download raw file**, then open the downloaded `.html` in your browser. No HTMLPreview service or server is required. GitHub's code viewer does not execute them. Keep any exported questionnaire or dashboard data private.

## Where your data lives

**Browser-only project:** Keep one current private progress JSON; open it in the optional offline dashboard and use Save progress. Reattach the newest file when restarting a chat. A dashboard preview is not a database, and ChatGPT and Claude do not automatically share user files between conversations. Status is **Exported, not synced**.

**Local connected setup:** Use [AGENTS.md](AGENTS.md) for Codex or [CLAUDE.md](CLAUDE.md) for Claude Code. The private SQLite tracker lives outside the public repo and supports one authorized writer at a time. Its saved state should be verified after every change. It does not require a hosted server.

No other user should be given your private tracker, resumes, application records or credentials. The public repository contains reusable code, not a shared database.

## End-to-end workflow

Open the [visual workflow map](JobSnob_Overview.html#workflow-map) or the [detailed text diagram](guide/End_to_End_Workflow.md). The [20 ordered managed application gates](guide/Application_Gates.md) bind each handoff to current evidence and separate approvals. An interrupted submission is reconciliation-only, never an automatic retry. [Preference feedback](guide/Preference_Feedback.md) applies only to confirmed applicant Pass decisions; employer outcomes inform follow-ups and evidence-based résumé evolution separately. Workflow-wide monitoring is a proposed future capability, not a feature of this candidate.

## Core workflows

| Ask | Result |
| --- | --- |
| “Find ten jobs in Singapore and Europe.” | Source-backed shortlist with duplicate and eligibility checks |
| “Show my dashboard.” | Opportunities, status, gaps, fit and next actions |
| “Pass on this job because it is too delivery-heavy.” | Exact role decision and a potential learning signal |
| “What are my recurring reasons for passing?” | At least two distinct confirmed Pass reasons; scoped flag/exclusion proposal, exact approval, and refreshed JD review |
| “Research this company and salary.” | Evidence, gaps, pay breakdown, work-life and location notes |
| “Tailor my resume for this role.” | Verified claims; independent PASS and verified PDF required for managed application |
| “Show what changed in my preferences.” | Compare previous and proposed rules with affected jobs |
| “Show my funnel and follow-ups.” | Verified attempt outcomes, conversion with coverage, next due actions |
| “Compare these offers.” | Like-for-like total compensation, career and constraints |
| “Check my Gmail for rejections.” | Exact attempt outcomes if mailbox read access is authorized |

**An employer's rejection is not your own Pass decision.** It is an outcome for one application, never a blanket reason to avoid the company.

Try [the fictional worked example](Examples/Applicant_Journey.md). Use the [career decision playbook](guide/Applicant_Playbook.md) for achievements, reusable questions, analytics, follow-ups and offers only when useful.

## Permissions

JobSnob cannot apply, message recruiters, change LinkedIn settings, move email, connect accounts or schedule recurring work without applicable permission. For each application, show the complete proposed form, resume, attachments and destination before requesting explicit final approval.

A job appearing in chat does not mean it has been persisted. Ask for **Save progress** to export a private note, or use the verified local tracker if that mode is supported.

## Additional references

[Full chat workflow](JobSnob_ChatGPT.md) · [Local installation](guide/Storage.md) · [Sourcing](guide/Sources.md) · [Screening](guide/Screening.md) · [Dashboard](guide/Browser_Dashboard.md) · [Resume and review](guide/Workflow.md) · [Scheduling](guide/Schedules.md) · [Candidate release notes](RELEASE_NOTES_1.2.3.md) · [Published release history](https://github.com/psab0226/jobsnob/releases)

**Research handoff for managed applications:** use the named read-only research-eligibility agent for eligibility before independent JD review and company/pay evidence before presenting research to the applicant. Distinct dispatches, exact input digests and evidence are mandatory; see [application gates](guide/Application_Gates.md). Missing research capability or unresolved hard eligibility blocks managed application work, not provisional discovery.
