# JobSnob

**Be picky. It’s your career.**

JobSnob helps you decide which jobs deserve your time, tailor your résumé and keep track of applications. It works with ChatGPT and Claude. Start with one job posting and a project you’re proud of.

[Two-page overview and FAQs (PDF)](JobSnob_Overview.pdf) · [Read online](JobSnob_Overview.md)

**Credits for the shortlist.** We adapted the name matching and weighted scoring code from [AI Job Search](https://github.com/ai-job-search-dev/ai-job-search) by Mads Lorentzen and contributors. [Career Ops](https://github.com/career-ops-hq/career-ops) inspired the separate quick pass. [Job Agent](https://github.com/kevin-2023-code/job-agent) inspired showing confidence and blockers separately. [Exact sources, changes and MIT license](guide/THIRD_PARTY.md)

## 100 saved jobs. Which five should you read first?

Give your local assistant a CSV or JSON export with full postings and say **“Shortlist five jobs. Show where my experience fits, what’s missing and who just missed the cut.”** Ask your assistant to compare the work you’ve done with the work you want next. A role can fit your résumé perfectly and still offer little of the ownership you want. The [personal comparison](guide/Shortlist.md) shows both scores, supporting examples and the trade-off. You choose which jobs get a full review. Nothing gets submitted.

Try the simpler phrase scan on fictional data offline from the project folder with Python 3.10+ and SQLite 3.38+.

```sh
python -B tools/shortlist.py --demo > demo.html
```

Open `demo.html` and look at the fifth pick. Would you trade some familiar work for more of the work you want next? [See how to use your own list](guide/Shortlist.md).

| Ask for | What you get |
| --- | --- |
| Setup | Confirm your goals, hard limits and project evidence once |
| Shortlist | A first reading order with ties and possible misses |
| Tailor | A résumé draft tied to confirmed examples for one reviewed role |
| Track | Your application history and latest status |
| Insights | A summary of outcomes and what you still need to learn |
| Dashboard | Interactive job and application dashboard, with status updates |

Use plain language, Claude Code’s `/shortlist` or Codex’s `$shortlist` where project skills are enabled. Browser chat can compare a few pasted postings manually. The offline report requires a local copy.

## What can I do with JobSnob?

- **Decide whether to apply.** Compare a role with your goals, experience and dealbreakers. See where you’re a strong match, what’s missing and what to ask the recruiter.
- **Write a stronger résumé.** Keep [facts, project stories and approved writing examples](guide/Stories.md) in your own profile. Start with one project. JobSnob asks about details that matter for the role and reuses confirmed answers, so you spend less time repeating yourself. [See how one story becomes three different bullets](guide/Editorial.md).
- **Pick up where you left off.** Keep a progress note in chat or use the local dashboard to see what you applied for, which résumé you sent and what needs follow-up.

For example, if you’re choosing between a higher-paying job and one with more ownership, tell JobSnob which matters more. Ask it to explain what would change its recommendation.

## Get started with ChatGPT or Claude

**For a quick job review, use your browser.** There’s nothing to install.

1. Open the [chat starter](JobSnob_ChatGPT.md). Copy the file contents or download the raw file.
2. Start a new conversation in [ChatGPT](https://chatgpt.com/) or [Claude](https://claude.ai/). Paste the starter or attach the file.
3. Paste the full job description and send this message.

> Help me decide whether to apply. Ask me about my goals and one relevant project. Then show me my strongest match, my biggest gap and one résumé bullet I can back up. Don’t apply for me.

**New in 1.0.0: private cloud tracker.** Set up one owner-only cloud dashboard and database per applicant using the [cloud deployment guide](guide/Cloud_Deployment.md). Cloud hosting requires eligible ChatGPT Sites access even for Claude users. Both assistants can use the same latest cloud snapshot; when browser access is unavailable, copy the snapshot and progress note manually. Native inline views do not automatically synchronize.

Say **“Show my dashboard”** to open an interactive dashboard of your ranked openings and application history in ChatGPT or Claude, where native previews are supported. Search, filter, select jobs and stage status changes. The notification inbox includes unread alerts, hold reviews and application events; optional scheduled delivery depends on the host and must be explicitly enabled and verified. No installation or hosting is required for the portable HTML fallback; a private cloud deployment is required for persistent browser saves. [Interactive dashboard template](guide/Browser_Dashboard.html) · [Browser dashboard instructions](guide/Browser_Dashboard.md). Confirm the change patch in chat to update the portable tracker; the portable dashboard is not a live database. For cloud users, review and confirm the exported patch under Import staged change patch from chat. In the deployed cloud dashboard, confirm Save staged changes for direct persistence and verified readback. If inline previews are unavailable, open the HTML file in your browser. A new chat needs the note; an optional local dashboard file can be attached for a read-only snapshot.

When you finish, say **“Save progress.”** Keep the note and attach it to your next chat. Chat scores are provisional. The note won’t automatically update a local tracker.

## Want a dashboard and application history?

Use **Codex or Claude Code** with a local folder. You’ll need Python 3.10 or newer. No server is required.

1. [Download the project ZIP](https://github.com/psab0226/jobsnob/archive/refs/tags/v1.0.0.zip) and extract it to a private folder on your computer. **Restoring a snapshot?** [Restore it before setup](guide/Storage.md). **Upgrading a local copy?** Back up your old folder and follow the [upgrade guide](guide/Upgrade.md) before setup.
2. Open the extracted folder containing `setup.py` in Codex or Claude Code. Ask Codex to read [AGENTS.md](AGENTS.md) or Claude Code to read [CLAUDE.md](CLAUDE.md).
3. Send this message and review any setup requests.

> Set up JobSnob for me. Guide me through my first job review, then show me my dashboard and what I should do next.

You can switch between Codex and Claude Code by using the same local profile with file access enabled in both tools. Close the previous session first. To move to a different computer, follow the [snapshot instructions](guide/Storage.md).

**Where are my files?** JobSnob 1.0.0 keeps personal data outside the code folder. Run `python tools/jobsnob_home.py` to see the active location. [Set up your own profile or move an older installation](guide/Storage.md). The private cloud mode uses its own database; the local SQLite profile is separate. Local hosting of the browser dashboard is planned for a later release.

**Keep your search private.** Remove sensitive details before sharing material with an AI service. Keep your working folder, snapshots and completed questionnaire out of GitHub. Share the public project link instead.

[Full walkthrough and troubleshooting](User_Guide.md) · [What’s new in 1.0.0](RELEASE_NOTES_1.0.0.md) · [Download stable release](https://github.com/psab0226/jobsnob/releases/tag/v1.0.0) · [Release history](https://github.com/psab0226/jobsnob/releases)

[Switch models with your private context](guide/Handoff.md) and reuse eligibility answers, verified examples and review rules.

**Optional, off by default.** [Reconcile LinkedIn Saved and Applied](guide/LinkedIn.md). Compare observations locally. Changing a listing requires separate permission and a host with job controls.

