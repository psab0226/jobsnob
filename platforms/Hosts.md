# Where JobSnob runs

JobSnob is a shareable **ChatGPT or Claude project**. The local database and PDF tooling are available where the host supports reading and writing a private folder.

| Environment | Instructions | Persistence |
| --- | --- | --- |
| ChatGPT project/browser | [JobSnob_Simple_Start.md](../JobSnob_Simple_Start.md) | Dated private note / dashboard export, not automatically synchronized |
| Claude project/browser | [JobSnob_Simple_Start.md](../JobSnob_Simple_Start.md) | Dated private note / dashboard export, not automatically synchronized |
| Codex local | [AGENTS.md](../AGENTS.md) and `python setup.py --host codex` | Existing private local SQLite |
| Claude Code local | [CLAUDE.md](../CLAUDE.md) and `python setup.py --host claude` | Existing private local SQLite |

Run `python tools/jobsnob_home.py` and confirm the private data folder before opening or modifying records. Then run `python tools/manage.py health`, `python tools/jobs.py check` and the applicable saved jobs/holds/notifications checks.

Independent reviewers require fresh contexts and an actual read-only execution boundary. Codex and Claude Code host permission inheritance is not sufficient evidence of OS-level isolation by itself; if isolation is unavailable, report reviewer pending rather than impersonating a fresh agent. Before using PDF tools, check installed dependencies and generated files. Before scheduling, confirm that the host can execute the actual cadence and can access the intended private tracker. Do not create duplicate schedulers.

No project-only browser chat receives automatic access to local SQLite or another assistant's private records. Do not require public servers or ChatGPT Sites to deliver ordinary onboarding, discovery, research, dashboard previews and drafting.

**Research handoff for managed applications:** use the named read-only research-eligibility agent for eligibility before independent JD review and company/pay evidence before presenting research to the applicant. Distinct dispatches, exact input digests and evidence are mandatory; see [application gates](../guide/Application_Gates.md). Missing research capability or unresolved hard eligibility blocks managed application work, not provisional discovery.
