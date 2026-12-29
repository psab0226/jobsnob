# End-to-end workflow and feedback loops

See the [visual overview](../JobSnob_Overview.html#workflow-map). The coordinator owns the private tracker and the applicant owns all approvals. The [application gates](Application_Gates.md) enforce the managed-application path. Provisional search and manual, genuinely reported outcomes remain useful when managed capabilities are unavailable.

```mermaid
flowchart TD
    U[Setup or restore private state and check capabilities] --> P[Confirmed profile, evidence, base resume and approved rules]
    P --> D[Authorized sources and scheduled discovery]
    D --> S[Full JD and duplicate / hold checks]
    S --> E[Research and eligibility agent]
    E -->|Mandatory eligibility resolved| J[Independent blind JD review and score]
    E -->|Unclear or unmet: pending / ineligible| T
    J --> T[Prioritized dashboard]
    T --> C{Applicant decision}
    C -->|Pass| L[Confirm at least two distinct Pass reasons and propose rule]
    L -->|Exact applicant approval; stale rankings pending| P
    C -->|Hold or more research| T
    C -->|Already applied; actual report| H
    C -->|Interested: verified eligible and PASS only| F[Inspect form and clarify gaps]
    F --> R[Research and eligibility agent: company and pay]
    R --> M[Present research and confirm motivation / compensation]
    M --> W[Resume writer]
    W --> V[Independent application reviewer]
    V -->|Fail: fresh run, revalidate all prerequisite gates| S
    V -->|Pass| A[Applicant content approval]
    A --> PDF[Generate and verify PDF]
    PDF --> X[Exact application preview and separate approval]
    X --> Q[Durable one-shot submission claim]
    Q --> O[Verified receipt and tracker readback]
    O --> H[Outcome tracking and follow-ups]
    H --> K[Funnel, calibration, follow-ups and offer comparison]
    K --> T
    H --> B[Resume evolution and verified achievements]
    B -->|Applicant approves base change| P
    J -.-> I[Proposed workflow-wide improvement agent]
    L -.-> I
    V -.-> I
    Q -.-> I
    H -.-> I
    I -.->|Proposals only; owner approval and regression tests| P
```

## Feedback rules and current coverage

| Loop | Current status | Inputs and outputs |
|---|---|---|
| Candidate Pass learning | Implemented in this PR: versioned approved rules and validated JD handoff | Record exact role/requisition, reason, date and source. Cluster verified personal Pass reasons; propose rules with counterexamples, impact, and owner approval. Approved rules are bound to every subsequent verified JD review; stale or incomplete assessments leave the role pending. See [Preference Feedback](Preference_Feedback.md). See [Screening](Screening.md) and [Applicant Playbook](Applicant_Playbook.md). |
| Employer outcomes | Existing tracking; do not confuse with preference learning | Match explicit employer feedback and outcomes to exact attempt. Outcomes can inform positioning and supported qualification gaps, never silently change preferences or treat silence as rejection. |
| Resume evolution | Existing documented process | Compare recurring evidence/positioning signals across distinct applications; propose verified changes to the correct base, require approval. See [Workflow](Workflow.md). |
| Workflow-wide improvement | Proposed; no dedicated monitor agent or automatic self-modification in this PR | Independently inspect gate failures, avoidable passes, reviewer disagreements, feedback, iteration counts, duplicate attempts and measured funnel coverage. Suggest targeted prompt/tool/gate changes with evidence, owners, success metrics and regression tests; never silently change scoring, policy or agent instructions. |

A recommendation that the applicant passes, an employer rejection, and an independent reviewer rejection are three distinct events. Store their meanings separately. Incomplete metrics and unavailable providers remain explicitly unknown. Do not invent an always-running monitor; the proposed review would run on demand or on an explicitly authorized schedule if the host can read the private tracker.
