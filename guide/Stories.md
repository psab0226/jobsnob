# Remember the evidence and adapt the wording

Use three layers when tailoring. The applicant can start with one achievement. Build the next story only when a posting makes it relevant.

1. **Facts.** Keep the verified record in the private inventory. Give each fact a stable ID and record the project, source, owner, date, scope and caveats. Quote only the confirmed part in the story index. Keep pending answers out of drafts.
2. **Stories.** Connect facts from one project into a problem, personal action and result. A decision, measurement method or handoff may be the missing link. Use empty lists for unknown context or outcomes. Never invent causation. Compare competing stories by how directly they answer the posting, then preserve the decisive detail when shortening.
3. **Writing examples.** Keep alternate versions by role family and story. A draft is a suggestion. Only reuse wording the applicant approved, with a reference to that approval. Use examples for style only. Recheck each claim against the facts, including skills, titles and numbers. Never derive facts from examples.

## Workflow

Run `python tools/stories.py` to read the current revision and inventory digest. Read the full inventory and the latest private packet. For first use, index only relevant lines. Keep existing IDs and originals. For each priority compare the strongest recent story and earlier example. Identify the missing fact that could change the choice. Ask one focused question when needed, accept a skip and use narrower wording if unanswered. Save confirmed answers using the [inventory procedure](Workflow.md) before refreshing links. When asking for approval of a draft, separately ask whether to remember its wording for similar roles.

The main assistant prepares a complete packet in Private/Packets, merging with the last Private/Career/Stories version. Retain other projects and retire superseded examples. Check every quotation against a line containing its ID. After inventory changes, use `python tools/stories.py --status` for the revision and new digest. Reconcile all affected facts and retire or reconfirm obsolete examples before updating the digest. Use `python tools/stories.py --save Private/Packets/stories.json` and check the new revision. Stale writes stop. The tool checks references and literal excerpts. The assistant verifies meaning and applicant approval. Never copy private output into the repository.

The writer receives the compiled stories, full verified sources, posting and applicable style examples. Draft from the facts, using [editorial checks](Editorial.md). Lead with the strongest relevant part of the story. Compare the final page to the selected story and name any missing link. In chat-only mode keep the three sections and unresolved questions in the private progress note.

## Fictional packet

For inventory lines “F1 Missing forms delayed referrals”, “F2 Designed a checklist” and “F3 Nurses tested it at two clinics”, the following is a starting packet. Replace the digest with the actual value and parent with the current revision. This example does not establish faster processing.

```json
{
  "parent": 0, "inventory_sha256": "replace-after-review",
  "facts": {
    "F1": {"project":"clinic","status":"confirmed","quote":"Missing forms delayed referrals"},
    "F2": {"project":"clinic","status":"confirmed","quote":"Designed a checklist"},
    "F3": {"project":"clinic","status":"confirmed","quote":"Nurses tested it at two clinics"}
  },
  "stories": {
    "S1": {"project":"clinic","need":"Workflow design","problem":["F1"],"action":["F2"],"result":["F3"],"limit":"Pilot only"}
  },
  "examples": {
    "W1": {"story":"S1","family":"Operations","wording":"Designed a referral checklist that nurses piloted at two clinics.","status":"draft"}
  }
}
```
