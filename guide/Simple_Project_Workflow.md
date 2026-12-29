# JobSnob — simple project workflow

**Goal:** Share a reusable ChatGPT or Claude job-search assistant, not a hosted SaaS. The public repository contains reusable instructions, local tools and fictional examples. Each friend creates their **own private** project, profile and history. Never copy the author's personal Job Apps database, resume, emails or application answers into the public repo.

## What a user gets

1. **Start and understand the user.** Ask only for missing goals, preferred roles, markets, compensation expectations, work-life constraints and job-search permissions. Accept their existing resume and examples of work. Restore an existing tracker or dated private progress note before asking onboarding questions again.
2. **Find jobs.** Reuse an existing authorized job-selection task, LinkedIn alerts/Saved/recommendations, selected feeds or manual postings. If none exists, suggest a simple periodic employer search or alerts and ask before scheduling. Every source is optional. Label inaccessible sources as incomplete, never zero results.
3. **Evaluate and rank.** Review the full employer posting, eligibility and duplicate/application history. Explain career fit, pay, company evidence, travel, work-life evidence and unknowns. Run a separate independent JD reviewer where the host actually supports isolated review; otherwise explicitly mark it pending.
4. **Show the dashboard.** Display opportunities, priorities, pending checks, applied/rejected/interview outcomes and holds. Let the user accept, hold, reject or ask for more research; track why they decline.
5. **Apply deliberately.** Research the company and team; create a tailored resume from confirmed experience; obtain an independent reviewer PASS on claims and layout; show the full application and PDF before asking for permission. Never apply, contact an employer or change account settings without approval for that exact action.
6. **Track outcomes (optional Gmail).** After the user connects Gmail or another permitted mailbox, identify receipts, interviews and rejections. Match the exact employer, role, requisition and attempt; preserve dates and history. No Gmail access means manual update, not failure of the rest of JobSnob.
7. **Learn from user decisions.** When a user personally declines an opening, record the specific reason and classify it (wrong work, seniority, location, compensation, visa, WLB, domain, product ownership, etc.). After repeated verified decisions, *propose* new screening rules and show which roles they affect; obtain approval before changing filters or weights. A rejection **by an employer** is tracked as an outcome, not treated as user preference or an employer blacklist.

## One user, one tracker

There are two realistic no-new-server choices, depending on actual host capabilities:

| Mode | Where records live | What works | Important limitation |
| --- | --- | --- | --- |
| **Local connected mode** | One private SQLite tracker outside the public repository | Local Codex / Claude Code can read, update and verify records and export a local dashboard; scheduling depends on available local runtime | A normal ChatGPT browser chat cannot automatically read a user's computer files or write SQLite without a verified connection |
| **Project chat / portable mode** | One current private progress JSON held by the user | Research, shortlist, status recommendations, resume drafts, Gmail access where connected, interactive dashboard previews where supported | A chat UI alone is **not** a persistent database; cross-chat and cross-platform writes do **not** automatically synchronize |

**Default to project chat for a friend who wants to try it without setup.** Offer local connected mode if they want reliable persistent records and have supported local tooling. Never create a hosted Site merely to make a demo work. Never represent an inline dashboard or a conversation mention as a saved database change.

### What "saved" must mean

- **Local connected:** An authorized update to the user's existing private tracker succeeded and was read back. Give the record ID/revision and outcome.
- **Portable:** The user received the complete updated private progress note/export and can keep it. Say **Exported, not synced**. Do not say that a database was updated.
- **No writable storage:** Say **Not saved**. Keep the discovery results in chat for review and offer an export. Do not create another tracker or silently discard findings.
- **Automation:** A scheduled run means discovery occurred **only if run evidence exists**. A separate verified update is necessary to claim the dashboard changed. If delivery is not reliable, use on-demand searches.

## The simple end-to-end loop

```text
User's goals + resume + confirmed preferences
                  |
   Existing alerts/tasks, web search, manual JD
                  |
   Research + JD review + eligibility + dedupe
                  |
   Proposed shortlist -> dashboard and decision
                  |
  [apply] [hold] [reject] [need information]
                  |
      Resume tailor + independent review
                  |
     Explicit application approval + receipt
                  |
        Gmail outcome or user report
                  |
    Tracker update + explain new lessons
                  |
    Propose revised screening rules (opt-in)
```

### Two different rejection signals

- **Employer rejected me:** Update the attempt. Keep the company eligible for future roles. Never use this event alone to infer a fit rule.
- **I rejected this opportunity:** Preserve the user's reason as a preference signal. Use those reasons to improve future JD screening after explicit review. Do not silently lower scoring weights or blacklist all roles from a company.

## Test the *workflow*, not hosting

The local CI gate validates with fictional records: onboarding; manual and source-based discovery; exact job deduplication; ranking / holds; application preview and user confirmation; separate independent-review capability and fail-closed outcome; employer-rejection matching; user-rejection learning; saved/exported state labels; and reload/portable continuity. Use the already existing local regression suite and browser tests. Any feature requiring real Gmail/LinkedIn/scheduler access is tested separately with user permission and labeled **unverified** if unavailable. No two-user cloud Site, self-hosted runner, private D1, or real-browser-login service is a prerequisite to sharing this project.

## Five-minute friend setup

1. Share the public repository's **ChatGPT starter** and project instructions, or the Claude equivalent.
2. Friend creates their **own private project**; opens the chat starter and provides a resume or one work story.
3. JobSnob asks about goals and desired job sources, suggests alerts if none, and ranks the first posting.
4. A dashboard preview is shown; if chat-only, the friend saves one current private progress file after decisions.
5. For persistent automated tracking, optionally connect their own supported local tracker. Gmail and browser integrations are opt-in, never required to get started.

**Scope guard:** Do not add a server, public multi-tenant app, private Site provisioning, GitHub Actions browser-authentication runner, or auto-apply service to solve this local/project workflow. Only add such an extension after a separately approved product decision with a concrete user need.


**Mandatory managed applications:** Follow the [application gate contract](Application_Gates.md) before each handoff, including sourcing presentation before motivation, clarifications before writer dispatch, independent PASS, exact content approval, PDF verification, exact transmission approval, and receipt/readback. If validator or independent reviewer is unavailable, stop managed application work rather than treating a checklist or provisional result as verified. Existing historical/manual outcome reporting stays separate.

**Research handoff for managed applications:** use the named read-only research-eligibility agent for eligibility before independent JD review and company/pay evidence before presenting research to the applicant. Distinct dispatches, exact input digests and evidence are mandatory; see [application gates](Application_Gates.md). Missing research capability or unresolved hard eligibility blocks managed application work, not provisional discovery.

**Approved Pass learning:** follow [the validated feedback contract](Preference_Feedback.md). Confirm exact candidate Pass events (not employer outcomes), propose a rule from distinct reasons, require exact applicant approval, and bind current approved rules and one finding per rule to every verified JD review. No silent policy or scoring-weight changes.
