# JobSnob local-first release acceptance

Run from the exact candidate commit in a disposable checkout with **fictional records only**. No private applicant files, Gmail messages, access tokens or browser profiles may enter CI.

## Mandatory automated gate

Run `python -B tools/release_qa.py --browser` with Python 3.10+, Node 24+, SQLite 3.38+, and the documented PDF and Playwright prerequisites. The existing GitHub Actions workflow runs this suite on pull requests.

- Startup/new and returning user: profile continuity, missing answers, source choices and no unintended second tracker.
- Source intake, job duplicate matching, approval/status safeguards, holds and applications.
- Local SQLite storage/backup integrity and private path safety.
- JD and résumé evidence constraints, independent-review capability checks and failure states.
- Optional Gmail/LinkedIn/schedule **simulation only**; a real integration requires separately authorized live host evidence.
- Dashboard browser behavior at mobile/tablet/desktop widths, safe HTML, search/filter, status staging, and patch/export continuity.
- All mandatory managed application stages, skipped/reordered/mismatched gates, independent research handoffs, one-shot claim and receipt/readback, preference learning approval and stale ranking invalidation.
- Overview workflow map visibility, responsive layout, offline operation and candidate artifact consistency.
- PDF layout/integrity tests where included in the existing suite. Missing dependencies remain blocked, not passed.

## Scope boundary

No hosted Site, D1 database, self-hosted QA runner or server integration is part of this local-first release. Legacy cloud-specific tests are not required after the cloud implementation is removed. Historical QA notes remain available as history; do not read a previous version's cloud acceptance as a promise in the current distribution.

**An isolated simulated integration is not a live Gmail, LinkedIn or ChatGPT scheduler test.** If those integrations are unavailable, keep them opt-in and label them unverified, without blocking the user's manual project workflow. The project must never invent an independent reviewer outcome or a database save.

## Release checklist

1. Verify current branch, source versions and full change list.
2. Run automated suite and browser/PDF checks on fictional data; inspect errors and regressions.
3. Check all README/starter/overview/user-guide links and copy to ensure no mandatory hosting or misleading persistence claims.
4. Run a private fresh-chat new-user and returning-user workflow where supported; missing host capability is explicitly blocked, not passed.
5. Preserve prior stable releases and their notes for rollback. Do not publish new stable artifacts without release-specific approval. Merge only after the appropriate code gates pass.

The current public GitHub repository is reusable code and instructions. No user's personal Job Apps database or external integrations should be changed during repository QA.


**Mandatory managed applications:** Follow the [application gate contract](Application_Gates.md) before each handoff, including sourcing presentation before motivation, clarifications before writer dispatch, independent PASS, exact content approval, PDF verification, exact transmission approval, and receipt/readback. If validator or independent reviewer is unavailable, stop managed application work rather than treating a checklist or provisional result as verified. Existing historical/manual outcome reporting stays separate.

**Research handoff for managed applications:** use the named read-only research-eligibility agent for eligibility before independent JD review and company/pay evidence before presenting research to the applicant. Distinct dispatches, exact input digests and evidence are mandatory; see [application gates](Application_Gates.md). Missing research capability or unresolved hard eligibility blocks managed application work, not provisional discovery.
