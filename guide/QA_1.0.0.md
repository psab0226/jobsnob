# JobSnob 1.0.0 — acceptance sign-off
Date: 2026-12-23. Only fictional applicant records; no external applications, communications or private applicant data used.

| Test | Result |
|---|---|
| Worker unit/integration tests using local SQLite as a D1 adapter: owner isolation, authentication and same-origin writes, persistence, revision conflicts, idempotency, status and eligibility guards, notice history and due checks | Pass |
| Standalone dashboard DOM tests: snapshot, filtering/sorting, submission/outcome, patch staging, duplicate/eligibility guards, notification count/read/review/resolve | Pass |
| Owner-only dedicated live QA Site: sign-in required, fresh empty tracker at revision 0, import two fictional jobs at rev 1, hold at rev 2, submission at rev 3, interview at rev 4 | Pass — revisions and readbacks in the browser |
| Live application outcome after reload | Pass — one attempt and one interview, same ID and résumé version |
| Live inbox: favorite, holds, due, submission and interview alerts | Pass |
| ChatGPT 6.2 Sol Medium in temporary chat: public full starter, empty tracker, interactive two-job view, click-tested status staging, evidence inventory, shortlist, eligibility, grounded résumé bullet and revision-4 readback | Pass |
| Claude Opus 5.6 Medium in incognito chat: initial URL retrieval yielded excerpts; attached full starter, cloud guide and HTML to complete onboarding, manual scoring, eligibility, grounded résumé bullet, notification and single-attempt history | Pass after attaching source files |
| Claude inline widget: clicked Applications and Notifications to verify history; exported two actual staged changes at base revision 4 | Pass |
| Live cloud: deployed the import/review/confirm patch control; imported Claude widget patch, verified revision 5 after reload; QA-J1 active, QA-J2 still held, one interview, old hold archived, requested review and four unread notices | Pass |
| Replay of base revision 4 patch after rev 5 | Pass — rejected as stale; confirm disabled |
| Claude reconciliation using exported rev 5 JSON and audit trail | Pass — both changes once in order; correct statuses, counts, unchanged scores, favorite and timezone |
| Documentation and overview PDF | Pass — updated and two-page PDF inspected |

## Boundaries
New-user workflows were exercised with isolated temporary/incognito conversations and a newly provisioned fictional QA database, not newly registered accounts. Cloud setup requires individually eligible ChatGPT Sites access and an owner-only instance; Claude works via manual export/import if its browser cannot authenticate to that Site. Native views stage changes, not live database writes. Initial Claude URL fetching was incomplete and its first generated widget had a patch schema mismatch; attaching full source instructions corrected it. Native UI varies by model/host, so the tested standalone HTML and cloud Site provide the deterministic fallback. The snapshot remains authoritative; the standalone view exports patches, not full snapshots. Next-action text is a separate applicant/assistant-authored field, not automatically rewritten by status changes. Automatic archive transitions are visible in the ledger and triggering event, not a separate audit event. Scheduled push/email delivery and new-account platform eligibility were not tested or claimed. No existing applicant tracker was used. Local browser hosting is planned for a future release.

**Release scope:** browser core workflows with verified manual chat-to-cloud handoff, per-user private cloud persistence, and existing portable/local workflows. No universal auto-sync or provider-native plugin integration is included.
