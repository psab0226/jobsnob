# JobSnob 1.0.0

The first semantic-versioned release candidate. Historical v9 and earlier releases remain unchanged. Future releases use major.minor.patch: incompatible changes increment major, compatible features minor, fixes patch.

- Owner-only private cloud dashboard and individual D1 database, with revision-controlled status/notice saves, audit events and verified readback.
- Interactive search, sorting, filters, opening/application actions and notifications, including favorite employers and due hold reviews.
- Portable standalone HTML and progress-note fallback for ChatGPT and Claude; no automatic host-to-host synchronization.
- Updated setup, storage, browser, scheduling and cloud deployment documentation. Local browser hosting is planned for a later release.

## Release gate
Local automated Worker tests verify owner isolation, auth/origin guards, persisted versions, stale revisions/idempotency, notices, eligibility and status transitions. A live private QA deployment and new-user ChatGPT and Claude walkthrough must pass before promotion to main or publishing v1.0.0. No automatic scheduled push is included. No live host test is implied by passing a mock database test.
