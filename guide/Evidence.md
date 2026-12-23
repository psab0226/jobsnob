# Keep the proof when shortening a résumé

## Before drafting

Follow [the editorial workflow](Editorial.md) first. Preserve connected evidence across linked inventory records, including who made a decision or measured a result.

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

## Fit a one-page draft before review

For the structured one-page layout, identify the posting’s three decisive needs before writing. Map each to a confirmed inventory ID and the specific outcome, audience or scope that supports it. Prioritize direct evidence of the work and its result. Keep customer context when it distinguishes similar achievements. Separate training attendance from independent use, reach from sustained use and commercial expansion from renewal ownership. State missing evidence in review notes. Never turn a gap into a résumé claim.

Keep indispensable facts in the core draft. Prepare up to eight distinct, relevant reserve bullets in order of importance, including earlier employers. Verify the wording, employer and section for each against the private inventory. Omit filler and duplicate outcomes. Define wording checks for the strongest supported needs before measuring. These can require an optional bullet even when the core fits.

Use a private JSON packet containing `draft` (Resume_Layout format), `checks` (the list above) and `options` (an ordered list). One fictional option is `{"id":"E07","need":"Clinical rollout","role":0,"group":1,"text":"Co-designed the intake process for 12 clinics."}`. Positions start at zero. Include only verified IDs registered in the private Shortlist.json evidence map.

Run `python tools/fit_evidence.py Private/Packets/selection.json`. The adjacent .fit.json holds the initial measurement and result. For review, use the returned draft, digest and selected size. Use an optional `preferred` list of up to three additional wording checks in the same format as `checks`, without `avoid`. Each should test one distinct supported connection, such as an audit and the result in the same bullet. Keep essential facts mandatory. At 10–10.5 pt the fitter maximizes preferred coverage before choosing larger type, fewer additions and earlier ranked options. Below 10 pt it prioritizes readability. Review missing preferred details separately. It checks wording, not truth or employer attribution. If no combination qualifies, return REVISE with the measured gap. Never change margins, pad text or bypass independent review. Use the normal measurement path for flexible layouts.

For a short page, first offer two or three strong options. Search the remaining verified inventory across roles for an additional `reserve` array in the same format. Provide `needs` as an ordered array of exact need labels. When the first pass stays sparse the fitter retrieves matching reserve items in need order up to eight total. Supply distinct IDs, correct positions and applicant-specific wording. If it still fails, return the gap for new evidence. No filler. A check may specify a zero-based `role` to keep a different employer from satisfying it. Exclusions still apply globally. The chosen attempt reports `one_word_ends` for review. Inspect the summary and bullets before approval. The flexible renderer reports bullet continuation positions. Preserve facts if a clean break is impossible.
