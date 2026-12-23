# JobSnob 1.1.0-rc.5 — unpublished candidate

- Fixes new-user startup after verified private tracker provisioning; require explicit storage choice, prevent duplicate trackers, and support portable manual onboarding without calling it live.
- Adds standalone fresh ChatGPT project instructions and capability-aware fallback; questionnaires can be attached to the private conversation.
- Known ChatGPT host limitation: project-only memory disabled cloud Work in live testing. Full private cloud onboarding passed in a fresh default-memory project with explicit data boundaries; choose the confirmed portable/local fallback where tools are unavailable. Never change memory settings or assume live access.
- Known LinkedIn provider bug: Saved badge may count drafts and hidden/flagged postings. Reconcile accessible IDs, report partial provider coverage, never invent missing jobs or advance the complete checkpoint. A stable known discrepancy alone does not block release.
- Adds regression coverage for storage choice, clean provision, returning portable snapshot and duplicate prevention. No schema changes.
