# JobSnob 1.2.1 — Simpler, local-first ChatGPT and Claude projects

**Find the right next job — not just the next job.**

This release makes JobSnob easier to share as a **private ChatGPT or Claude project**, without setting up hosting, a shared service or a new cloud database.

## What's improved

- **Five-minute starting point:** Use [JobSnob Simple Start](JobSnob_Simple_Start.md) in a private ChatGPT/Claude project, add your own résumé or JD, and begin. The detailed workflow is still available for complex applications.
- **End-to-end job-search assistant:** Reuse existing job alerts and automated selections; if none exist, suggest manual employer searches or opt-in alerts. Check full JDs, hard eligibility requirements, job duplicates, role ownership, career alignment, company and salary evidence.
- **Review and decide on a dashboard:** Keep interested, research-needed, held, personally passed, applied and employer-outcome statuses distinct.
- **Tailor and review applications:** Research employers, write resumes from confirmed experience, seek genuinely independent reviews where supported, check PDFs, and ask before each actual submission.
- **Optional Gmail rejection tracking:** Connect a supported mailbox only with permission. Match messages to the exact application; ambiguous messages and silence are not rejections.
- **Learn from personal decisions:** Group reasons users **pass on jobs** and propose new JD-screening rules for approval. Employer rejections remain application history and do not blacklist the company.
- **Local-first storage:** Keep a private dated progress export in normal browser chat, or use the verified private SQLite tracker in supported local Codex/Claude Code environments.

## Simplification

Removed the optional hosted Sites Worker, D1 cloud deployment files, cloud-only test harness and the need for a self-hosted authenticated QA runner. Updated the README, overview, starter, storage, dashboard, onboarding and release QA guidance to match. The local SQLite and standalone HTML dashboard remain.

## Important limitations

- **Browser chat is not a synced database:** A dashboard shown in a ChatGPT or Claude chat does not automatically write to a persistent tracker or transfer to another conversation. Save the dated progress note; it is **exported, not synced**. Persistent local SQLite requires an assistant with verified access to the owner's local folder.
- **Independent reviewers, PDFs, Gmail, LinkedIn and scheduled searches depend on the host and permissions.** If unavailable, JobSnob must report the step pending; it must not impersonate a reviewer, claim a submitted application or assume scheduled delivery.
- **Some LinkedIn Saved counts include listings not accessible to the tool.** Reconcile visible posting IDs and mark partial coverage rather than claiming a full inventory.
- **Previously hosted trackers are not automatically migrated.** Users of older private Sites installations should keep their existing deployment and private backups until they explicitly choose and verify a supported migration.

## Upgrade and rollback

Back up your private progress export, application history and original résumé. Browser-project users can replace the project instructions with the new [Simple Start](JobSnob_Simple_Start.md) and restore their latest private note. Local users should install a clean 1.2.1 code checkout beside their current version, preserve their existing private SQLite folder, run health and record checks, and confirm history before resuming. Do not reset onboarding or add a second tracker.

To roll back, retain the previous code/instructions and private backup; reconcile any newer application records before reverting. **No schema migration or automatic account changes are performed by this release.**

## Acceptance

Full automated local release regression and real-browser UI tests are required on this release candidate. These tests use fictional data. Optional provider-specific live tests are not claimed by the local gate. No personal job application data is included in the public repository.

[Getting started](README.md) · [User guide](User_Guide.md) · [Local storage](guide/Storage.md) · [Upgrade guide](guide/Upgrade.md) · [Release QA](guide/Release_QA.md)
