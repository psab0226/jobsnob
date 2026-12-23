# JobSnob 1.1.0

## What’s new

- Mandatory initialization: identifies new versus returning users, restores their verified private profile and existing tracker, skips confirmed questions and prevents duplicate trackers.
- New-user onboarding: optional questionnaire or conversation, explicit storage selection, verified empty owner-only cloud tracker where supported, or private local/portable fallback.
- Startup readiness: verifies owner, live database revision and coverage, source permissions, review capabilities, schedules and other prerequisites before operating.
- Optional LinkedIn sourcing: authorized read-only alerts, recommendations and Saved Jobs; verify account, ask users to sign in/configure alerts themselves, and reconcile preferences and posting IDs. No automatic external actions.
- Stable update discovery: startup checks and an informational upgrade notice with direct release notes; no automatic install, downgrade or migration. Dashboard includes a release-notes link.
- Repeatable unit, regression, storage, cloud and real-browser acceptance tests, with a release QA workflow. Cloud Worker now packages its D1 migration and reports its actual version.

## Known limitations (2)

1. **ChatGPT project-only memory:** cloud Work was unavailable in live testing. Full private cloud onboarding passed in a default-memory private project with explicit data boundaries. If unavailable, choose a confirmed portable/local fallback; never silently change memory settings or assume live access.
2. **LinkedIn Saved count:** the badge may include drafts and hidden/flagged jobs that cannot be enumerated. Reconcile accessible IDs and report partial coverage; never invent missing IDs or advance the complete-source checkpoint.

## Upgrade safely

No schema migration is required. Back up the private profile/tracker and keep the existing installation for rollback. Download the source ZIP, use the new code/starter with the same verified private tracker, confirm revision and permissions, and resume only after health checks. Existing 1.0.x installations will not retroactively gain automatic notices; use this release page or opt into GitHub release notifications. Existing cloud deployments are not automatically changed. Never re-onboard an existing user solely because the version changed.

[Upgrade guide](https://github.com/psab0226/jobsnob/blob/v1.1.0/guide/Upgrade.md) · [Release awareness](https://github.com/psab0226/jobsnob/blob/v1.1.0/guide/Release_Updates.md) · [QA gates](https://github.com/psab0226/jobsnob/blob/v1.1.0/guide/Release_QA.md)
