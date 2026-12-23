# JobSnob 1.2.0 — Flexible discovery and application-outcome tracking

## What's new

- **Reuse your existing discovery workflow.** Bring leads from a job-search agent, CSV/JSON export or feed. Verify source, freshness, completeness and sample output; reconcile duplicates against your existing tracker instead of launching another discovery agent.
- **Choose how to discover jobs.** Use manual postings, provider job alerts, periodic searches or a hybrid. If alerts are missing, JobSnob guides you through setting them up on the chosen platform. LinkedIn remains optional; its alerts, recommendations and Saved Jobs use the existing authorized read-only workflow.
- **Optional application-outcome tracking.** Connect the mailbox used for applications through a supported email connector or supported browser sign-in. Detect explicit rejections, receipts and interviews against confirmed attempts; ambiguous matches remain pending.
- **Feature-specific readiness.** Manual use requires no email or LinkedIn connection. Selected integrations require verified access; recurring tasks require separate approval and a verified run and delivery. No external applications, messages or provider settings changes are authorized by onboarding.
- **Safer intake and continuity.** Preserve the existing tracker, confirm coverage, treat incomplete postings as pending, and deduplicate incoming leads. Never infer a rejection from silence or an incomplete source check.

## Known limitations (3)

1. **ChatGPT project-only memory:** Cloud Work was unavailable in live QA with project-only memory. Verify current capabilities and choose a confirmed private fallback if needed.
2. **LinkedIn Saved count:** The provider badge may include unavailable drafts or hidden/flagged postings; reconcile visible IDs, report partial coverage and never advance a complete checkpoint without evidence.
3. **Host scheduler dispatch and delivery:** A one-time ChatGPT QA task was created successfully but no run or delivery was recorded after its due time; Run now offered inline execution, not timed dispatch. Do not assume this affects every schedule or host. Treat unverified schedules as pending, verify actual runs and delivery, and offer on-demand intake or manual checks when scheduling is unavailable.

## Acceptance status

Core regression (42 Python, 37 simulated onboarding and 40 real-browser acceptance checks), private cloud readback and genuine fresh-chat continuity (14/14) passed. Timed scheduler execution/delivery remains blocked by the observed host behavior; release is approved with that limitation. Live LinkedIn and email provider acceptance tests remain pending by choice, not passed. Verify the selected account and read access before enabling either feature.

## Upgrade

No storage schema migration is required. Back up your profile and tracker, replace the code/starter in a separate folder or project, and restore the same verified tracker. Keep existing permissions and schedules; enable new features only by choice. Existing cloud Sites are not upgraded automatically. No duplicate tracker, forced account connection or automatic update.

[Upgrade guide](guide/Upgrade.md) · [Discovery sources](guide/Sources.md) · [Schedules](guide/Schedules.md)
