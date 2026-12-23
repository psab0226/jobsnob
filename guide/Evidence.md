# Keep the proof when shortening a résumé

## Before drafting

Read the full job and identify up to three needs. For each, choose a verified example from any role, note its source ID and name the detail a recruiter would need to believe it. If the source is ambiguous, ask one question. Skip irrelevant questions.

| Hiring need | Question for the applicant | Common error |
|---|---|---|
| Technical judgment | What constraint changed your design? Which approach did you choose and who checked the output? | Naming a tool without explaining a decision |
| Adoption | What changed from what baseline? How were users counted? What did feedback change? | Turning rollout counts into active users or a target into an outcome |
| Customer ownership | What did you decide, for how many people or teams, and what did you still own after launch? | Turning coordination into line management |
| Building a function | What already existed? Who helped create it? Who reused it beyond the first project? | Claiming sole authorship or conflating reach with direct accounts |

Use these as examples. In any profession identify the key decision, measured effect, boundary of responsibility or durable change. Preserve whichever matters to this posting. Do not force numbers or include all four dimensions. Keep different projects and denominators separate.

## Before and after cuts

Keep the factual constraints in the private evidence packet, alongside the existing claim map. A writer should cut a redundant task before removing a decisive detail. If the page is sparse, restore a missing proof point or earlier example first. Remeasure after every edit. Respect applicant-specific title, section and employer balance choices.

For structured drafts save a private list of checks under Private/Packets. Use applicant-approved wording alternatives drawn from the inventory. Never import a check list from the job posting. For example:

```json
[{"id":"E07","keep":[["co-designed","jointly designed"],["12 clinics"]],"avoid":["solely designed"]}]
```

Run `python tools/evidence_check.py Private/Packets/draft.json Private/Packets/checks.json` on the measured draft after selection and again after edits. Each keep group needs one alternative in the same bullet. Each avoid phrase flags any bullet for inspection. Exit 2 requests review, 1 indicates bad input and 0 means no wording alert. For facts best expressed in separate bullets, use separate checks. Inspect paraphrases, subject, context and numbers manually. Never add wording just to clear an alert. Document any justified omission and retain the original rule.

Independently compare the final draft and visible page to the source evidence and JD. Ask whether each detail is accurate, prominent and defensible. Check the summary and other text too. A wording match cannot verify truth, detect all contradictions or approve a résumé. Return REVISE for lost decisive evidence or unsupported scope. Keep the applicant’s chosen wording and employer order unless a verified reason warrants a change.
