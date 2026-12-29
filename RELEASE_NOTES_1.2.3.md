# JobSnob 1.2.3 — Reliable application workflows

JobSnob remains a reusable, local-first ChatGPT or Claude project. No new hosting or infrastructure is required. Previous releases remain available for rollback.

## What's changing

- **Managed applications:** 20 ordered, evidence-bound gates from screening through tracker readback. Clarifying questions and sourcing presentation cannot be treated as optional; content approval and submission approval are separate. A durable one-shot claim prevents a second managed dispatch; interrupted submissions require reconciliation.
- **Dedicated research and eligibility:** a named read-only agent checks hard eligibility before independent JD review, then in a separate dispatch researches the selected company and compensation. The coordinator presents this research before asking for motivation. Independent reviewers remain separate from the writer and researcher.
- **Learn from your own Pass decisions:** at least two distinct, current confirmed reasons may support a scoped flag/exclusion proposal. Only exact applicant approval changes the active rule set. Every verified JD review binds the current rule digest and one finding per rule; stale assessments become pending. Employer rejections are separate.
- **Documentation:** end-to-end workflow map in the standalone HTML overview, detailed diagram, user guide, starters, dashboard/worksheet version labels and worked example. Existing outcome, résumé evolution, funnel and offer workflows remain available.

## Known limitations — carried forward

The first three limitations were recorded in [v1.2.0](https://github.com/psab0226/jobsnob/blob/v1.2.3/RELEASE_NOTES_1.2.0.md). They have not been independently demonstrated to be resolved. The local-first design removes the former hosting requirement, not the underlying host capability limitations.

1. **ChatGPT project-only memory and private storage access.** Some projects cannot access all of the tools or private state needed for the full workflow. The former hosted path is no longer shipped; use a verified local tracker or retain and reattach the latest private progress export. Do not change project memory settings automatically.
2. **LinkedIn Saved coverage.** The number shown by LinkedIn can include listings the assistant cannot read. Show partial coverage and reconcile accessible posting IDs; do not assume all saved jobs have been reviewed.
3. **Scheduled search delivery.** Creating a task does not guarantee a completed search or delivery of its results to the tracker. Verify actual execution, delivery and reconciliation before marking automation ready; offer on-demand searches or manual intake if unavailable.
4. **Optional live integrations.** Mailbox, LinkedIn and scheduler features depend on host permissions and access. Automated tests use fictional records; live provider access and real employer submissions have not been verified by the release regression suite.
5. **Managed applications depend on host capabilities.** Required independent agent contexts and permissions, executable validators, actual PDF verification and exact applicant approvals must be available. Otherwise the managed workflow stops; provisional search and manual application remain available. A locally verified PDF is not proof that bytes exported through another host/storage system are unchanged; verify the actual outgoing attachment.
6. **Workflow enforcement has a boundary.** Ordered gates validate evidence and one-shot submission state in the supported path. They cannot independently authenticate the truth of agent or human statements, guarantee host-level agent isolation, or intercept external actions outside that path. An interrupted submission needs reconciliation, not automatic retry.
7. **Private progress and migration.** Browser-only progress exports are not synchronized databases; retain and reconcile the latest export. Legacy hosted trackers are not automatically migrated. Keep a verified private backup and original résumés.
8. **Hiring outcomes.** JobSnob supports career decisions and truthful application preparation; improved interview or offer rates have not yet been measured.

## Update and validation

Preserve your private progress and approved base résumés; follow [upgrade instructions](https://github.com/psab0226/jobsnob/blob/v1.2.3/guide/Upgrade.md). Do not reinterpret legacy scores or Pass notes as verified new evidence. No automatic data migration to a hosted service.

See the [application contract](https://github.com/psab0226/jobsnob/blob/v1.2.3/guide/Application_Gates.md), [preference feedback contract](https://github.com/psab0226/jobsnob/blob/v1.2.3/guide/Preference_Feedback.md), [workflow map](https://github.com/psab0226/jobsnob/blob/v1.2.3/JobSnob_Overview.html#workflow-map) and [release QA](https://github.com/psab0226/jobsnob/blob/v1.2.3/guide/Release_QA.md). [PR #7](https://github.com/psab0226/jobsnob/pull/7) records the release test evidence and remaining capability limitations. Publication requires owner approval and passing automated regression and real-browser checks.
