# JobSnob 1.2.3 — release candidate

**Draft for review in PR #7. Not merged or published.** The previous stable release remains available. No new hosting or infrastructure is required.

## What's changing

- **Managed applications:** 20 ordered, evidence-bound gates from screening through tracker readback. Clarifying questions and sourcing presentation cannot be treated as optional; content approval and submission approval are separate. A durable one-shot claim prevents a second managed dispatch; interrupted submissions require reconciliation.
- **Dedicated research and eligibility:** a named read-only agent checks hard eligibility before independent JD review, then in a separate dispatch researches the selected company and compensation. The coordinator presents this research before asking for motivation. Independent reviewers remain separate from the writer and researcher.
- **Learn from your own Pass decisions:** at least two distinct, current confirmed reasons may support a scoped flag/exclusion proposal. Only exact applicant approval changes the active rule set. Every verified JD review binds the current rule digest and one finding per rule; stale assessments become pending. Employer rejections are separate.
- **Documentation:** end-to-end workflow map in the standalone HTML overview, detailed diagram, user guide, starters, dashboard/worksheet version labels and worked example. Existing outcome, résumé evolution, funnel and offer workflows remain available.

## User impact and limitations

Managed applications require executable validation, authentic separate agent dispatches, checked PDF, and actual exact approval and receipt evidence. If a capability is missing, JobSnob blocks managed applications rather than simulating success. Provisional search and genuinely manual outcomes remain available. The validator enforces the supported transition path, but cannot independently authenticate human/agent statements or intercept external actions outside it. Browser-only progress still requires private export and reconciliation; it is not automatically synchronized. Optional mailbox, LinkedIn and scheduling integrations depend on host permissions and access. A dedicated workflow-wide improvement agent is proposed, not part of this candidate.

## Update and validation

Preserve your private progress and approved base résumés; follow [upgrade instructions](guide/Upgrade.md). Do not reinterpret legacy scores or Pass notes as verified new evidence. No automatic data migration to a hosted service.

See the [application contract](guide/Application_Gates.md), [preference feedback contract](guide/Preference_Feedback.md), [workflow map](JobSnob_Overview.html#workflow-map) and [release QA](guide/Release_QA.md). PR #7 records the candidate's actual test evidence and remaining capability limitations. No release without owner approval and required regression gates.
