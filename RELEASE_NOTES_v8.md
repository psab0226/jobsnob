# JobSnob v8 · Development preview

## New

- **See why a job suits you.** The original shortlist matched phrases. You can now ask your assistant to assess each posting against your experience and what you want next. Expand “Why this score?” to see the evidence and trade-offs behind each provisional rating.
- **Keep your profile outside Git.** Codex and Claude Code can use the same private folder under your computer login, one at a time. Before upgrading an existing installation, [back up and move your profile](guide/Storage.md#profile-location-in-this-development-build).

## Improvements

- **Build stronger résumé bullets.** Onboarding asks what went wrong, what you did and what changed. Tailoring leads with the detail most relevant to each job. A new wording check flags missing evidence or overstated ownership for review.

## Bug fixes

- **Catch outdated scores.** JobSnob rejects assessment sheets when the postings, inventory, profile or scoring settings have changed.
- **Avoid an accidental fresh start.** Setup stops if it finds an older in-project profile or personal files without a tracker. Reconcile your records before continuing.

## Known limitation

ChatGPT and Claude on the web don’t automatically sync your local profile or application history. Say **“Save progress”** and bring the latest note and any needed files to the next chat.

---

# JobSnob v8 — 100 saved jobs. Which five should you read first?

With v7, you chose which postings to review in depth. In v8, you can start with a CSV or JSON export and see five jobs worth reading first, before spending time tailoring a résumé.

## New

- **Shortlist up to 1,000 saved postings locally.** See which phrases match your goals and experience, which roles conflict with your stated limits and which need more information. Previewing leaves your tracker unchanged.
- **Use five shortcuts** in Claude Code or Codex to set up your profile, shortlist jobs, tailor a résumé, track applications and review outcomes. In ChatGPT or Claude chat, you can ask for a manual comparison of pasted jobs.

## Improvements

- **See who just missed the cut.** Compare ties and close alternatives before choosing which jobs get a full review. The first pass uses phrase matches, so it can miss synonyms or misread requirements.

## Bug fixes

- **Conflicting copies get flagged together.** If two copies of a posting disagree on key details, the shortlist now holds both for review so the first copy cannot take a top spot by mistake.

[Try the shortlist](guide/Shortlist.md) · [Upgrade from v7](guide/Upgrade.md) · [Two-page overview and FAQs](JobSnob_Overview.pdf) · [Credits and license](guide/THIRD_PARTY.md)
