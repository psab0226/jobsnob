# Approved candidate feedback → independent JD review

Use the applicant's existing tracker or one portable private progress export. Never learn a preference from an employer's rejection, a reviewer rejecting a draft, a speculative inference, a scraped reason or silence. Existing pass notes without verified identity and user confirmation stay historical until confirmed. The tools validate the journal's structure and binding, not human identity or semantic truth.

## Workflow

1. **Record applicant Pass.** Capture the exact opening ID, employer, title, requisition or actual canonical URL, date, exact reason and actual applicant confirmation reference. A browser dashboard Pass stages a private decision only: reconcile it against the current revision, confirm identity and actual user intent, and record a feedback event; do not turn employer application_status rejected into Pass. The local checked operation marks the opening deferred/Rejected (an existing hold can still control presentation). Reconsidering a Pass requires an explicit new applicant decision; it preserves history.
2. **Propose a rule.** Cluster at least two distinct, current confirmed candidate Pass reasons, not duplicate listings. Specify the testable condition and scope, effect flag (surface a conflict/consideration without automatic exclusion) or exclude (keep a matching or unresolved opening outside verified ranking), counterexamples and predicted impact. Show the evidence and exact proposal digest to the applicant. No automated weight changes, unstated company blacklist or automatic creation.
3. **Approve or retire explicitly.** Record the applicant's exact approval of that proposal digest with the approval reference. The proposal must match the current approved rule set and its source Pass decisions must remain current. A replacement must identify the active rule it supersedes; retiring requires the exact current rule digest and applicant confirmation. Old events and prior rules remain in history.
4. **Read current approved rules before every JD review.** Include the exact returned rules and rules_sha256 in the blind reviewer packet, without other reviewers' ratings/conclusions. Report exactly one finding per rule: match, no_match, unknown, not_applicable; cite JD/profile evidence or explain why scope does not apply. Unknown is not no_match. An approved exclude that matches or cannot be resolved prevents verified ranking/managed application; flag rules do not change eligibility or the numerical weights. Keep the actual evidence and discuss trade-offs. The code checks coverage and binding, not the truth of the independent judgement.
5. **Validate and refresh.** Local score review must carry rules_sha256 and rule_findings; the managed screening event stores preference_rules, and jd_review stores the exact digest and findings. An approved-rule change makes prior scores pending rather than silently changing scores, and blocks an in-progress managed application until reviewed again. A genuine submission already started remains reconciliation-only: record its actual receipt, never retry. No-rule legacy scores remain usable where the current active rule set is empty; a rule newly approved requires a fresh reviewed score. A reconsidered Pass never silently retires an already approved rule; propose and approve a change separately.
6. **Measure outcomes.** Follow the existing calibration and Applicant Playbook: count distinct avoidable passes with available evidence and denominator, accepted recommendations and exceptions before/after a confirmed rule. Never claim improvements without actual observations. This is preference learning, not the separate proposed workflow-wide monitor.

## Local checked operations

In a normal revision-checked batch, use `{"op":"feedback","event": EVENT}`. Each event has exactly id, kind, date (YYYY-MM-DD), payload. Use an actual unique event ID. Read `python -B tools/jobs.py feedback` for current state, rules/digest and revision. The sole writer submits checked changes and verifies receipts. Generic preference writes cannot edit this reserved journal.

| kind | payload (exact keys) |
|---|---|
| pass | opening_id (canonical local integer as string), company, role, requisition (empty if unknown), url (empty only with requisition), reason, user_ref, origin (candidate) |
| reconsider | pass_id, reason, user_ref |
| propose | condition, scope, effect (flag/exclude), supporting_passes (distinct Pass event IDs), counterexamples, impact, supersedes (null or active rule ID), base_rules_sha256 |
| approve | proposal_id, proposal_sha256 (digest of the entire proposal event), user_ref |
| retire | rule_id, rule_sha256 (digest of active rule), reason, user_ref |

Digest values use canonical JSON via preference_feedback.digest. The event date is the actual decision date, not the date an agent merely read it. Do not treat proposal creation or a confirmation of an unrelated action as approval.

## Portable workflow

Keep the complete journal under `preference_feedback` in the same private snapshot, preserving it during dashboard export/reconciliation. Extract the current journal into a private temporary file when running the validator; use `python -B tools/preference_feedback.py PRIVATE_FEEDBACK.json start` only for a genuinely new journal, `... advance EVENT.json` for a confirmed transition and `... rules` for the validated active packet. Reattach the updated state to the same current progress export. Use `... check-review REVIEW.json` for rule coverage and blockers. The portable managed gate and PDF CLIs require `--feedback PRIVATE_FEEDBACK.json` bound to the current snapshot; never substitute an empty or stale journal. The code cannot authenticate user ownership or distinguish a deliberately fabricated alternate private file: verify the current revision and sources before using it. Missing validator execution or a genuinely independent reviewer leaves managed review pending. Provisional search can continue with limitations labeled.

