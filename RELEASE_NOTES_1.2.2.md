# JobSnob 1.2.2 — Better career decisions, simpler local progress

**Find the right next job — not just the next job.**

JobSnob remains a reusable ChatGPT or Claude project. This release addresses the independent applicant review by improving the decision workflow rather than building another hosted job-search service.

## What's new

- **Faster opportunity decisions:** Applicant-friendly Interest, More research, On hold and Pass actions; original posting links, requisitions, reasons, gaps, compensation and work-authorization information where verified.
- **Separate experience fit and career alignment:** Explain why an opportunity is worth pursuing, including trade-offs. Eligible openings may receive a clearly provisional ranking before independent review; a verified local ranking still requires the independent assessment.
- **One portable progress file:** Open the latest private JSON in the standalone dashboard and save a new file retaining the current snapshot, context and staged decisions. Reconcile the base revision and history before recording changes in a live local tracker.
- **On-demand career decision playbook:** Verified achievement/skills inventory, reusable answers, preference-learning explanations, application funnel and follow-up insights, and compensation/offer comparison within the existing project instructions.
- **Worked fictional example:** Try the experience using [the sample journey](Examples/Applicant_Journey.md) and fictional progress snapshot before providing personal information.

## Compatibility and limitations

- No hosting, new service, database schema migration or automatic account changes. Local SQLite remains optional and authoritative when connected.
- Browser-project progress must be retained and reattached (or explicitly saved to a supported private project) when switching chats or assistants. An exported file is not a synchronized database.
- Independent review, optional Gmail/LinkedIn, scheduling, PDF and submission capabilities depend on the assistant and permissions. Never claim an unavailable review, successful submission or verified scheduled delivery. LinkedIn visible listings can be incomplete.
- The playbook is conversational guidance, not a new automated application service. Applicant effectiveness and comparative hiring outcomes have not yet been measured.
- Older hosted trackers are not automatically migrated. Keep the existing installation and private backup until a migration is explicitly chosen and verified.

## Upgrade and rollback

Back up the latest private progress file, application history and résumé originals. ChatGPT/Claude projects can replace the instructions with [Simple Start](JobSnob_Simple_Start.md) and reattach their latest progress; reconcile any staged decisions before continuing. Local users should install a clean 1.2.2 checkout beside the existing version, preserve the same private SQLite folder and run health/record checks. Do not reset onboarding or create a competing tracker. Retain the prior code and private backup; reconcile newer records before rolling back.

## Acceptance

Publication is gated by the full existing local regression and real Chromium browser suite, using fictional data. This verifies workflow mechanics, not live provider integrations or actual hiring outcomes.

[Getting started](README.md) · [Overview](JobSnob_Overview.md) · [User guide](User_Guide.md) · [Career decision playbook](guide/Applicant_Playbook.md) · [Upgrade guide](guide/Upgrade.md)
