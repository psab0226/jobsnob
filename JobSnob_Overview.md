# JobSnob

## Find the **right** next job.
*Not just the next job.*

[Download HTML for offline viewing](https://github.com/psab0226/jobsnob/raw/refs/heads/main/JobSnob_Overview.html) · [Simple starter](JobSnob_Simple_Start.md) · [User guide](User_Guide.md)

**Viewing note:** This Markdown page opens directly in GitHub. For the visual HTML overview, download the file and open it in Chrome, Safari, Edge or Firefox. Third-party HTML preview services are not required.

JobSnob is a reusable job-search workflow for a **private ChatGPT or Claude project**. It helps people choose roles that fit where they want their careers to go, not just where they have worked before.

| Fictional opportunity | Experience fit | Career alignment | Decision |
| --- | ---: | ---: | --- |
| Product Manager | 8/10 | 9/10 | Review first |
| Product Operations | 7/10 | 8/10 | Review next |
| Delivery Lead | 9/10 | 5/10 | Hold |

Illustrative data only. Real rankings require full job descriptions, evidence, mandatory-criteria checks and salary/company research. Provisional rankings are useful before independent review; verified rankings are distinct. Try the [worked example](Examples/Applicant_Journey.md).

### End-to-end workflow

[Visual HTML map](JobSnob_Overview.html#workflow-map) · [Full workflow diagram and feedback loops](guide/End_to_End_Workflow.md) · [20 mandatory application gates](guide/Application_Gates.md)

**Discovery → eligibility agent → independent JD review → dashboard decision.** Interested jobs proceed through form inspection, clarifications, a separate company/pay research dispatch, research presentation, motivation and compensation confirmation, writer, independent reviewer, content approval, verified PDF, exact submission approval, one-shot submission claim, receipt and tracker readback. Hold or more research returns to the shortlist. At least two distinct confirmed applicant Pass reasons can support a scoped rule proposal; approval refreshes subsequent JD reviews. Employer outcomes feed follow-ups and evidence-based résumé evolution, not preference blacklists. Career decision support includes funnel analysis, calibration and offer comparisons. The workflow-wide improvement monitor is proposed, not implemented.

### What JobSnob does

- **Find and screen** opportunities using an existing authorized job selection task, manual posts, company sites or suggested optional alerts.
- **Compare** responsibilities, company traction, pay, location, work-life evidence and candidate goals; flag uncertainty.
- **Review on a dashboard**, with interested, more research, hold, pass and application statuses.
- **Write and independently review** tailored truthful resumes; show all application materials for exact approval before any submission.
- **Track employer outcomes** through optional authorized Gmail or user reports.
- **Learn from jobs the user personally rejects** and propose JD-screening improvements for approval. Employer rejections do not blacklist a company.

Managed applications stop if mandatory tools, verified eligibility, independent review, exact evidence or applicant approval are missing. Manual applications and provisional discovery remain available. See [candidate release notes](RELEASE_NOTES_1.2.3.md).

### Privacy and persistence

A browser chat exports **one private current progress JSON**; it does not automatically synchronize to other conversations. For optional persistent local tracking and PDF tools, use the same owner-specific SQLite folder with Codex or Claude Code. No hosted service or ChatGPT Sites setup is needed for core functionality.

Start by adding [JobSnob_Simple_Start.md](JobSnob_Simple_Start.md) to a private project and providing a resume or first job posting. Never copy another person's job history into the public repository.
