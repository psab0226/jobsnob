# JobSnob

**Be picky. It’s your career.**

JobSnob helps you decide which jobs deserve your time, tailor your résumé and keep track of applications. It works with ChatGPT and Claude. Start with one job posting and a project you’re proud of.

[Two-page overview and FAQs (PDF)](JobSnob_Overview.pdf) · [Read online](JobSnob_Overview.md)

## What can I do with JobSnob?

- **Decide whether to apply.** Compare a role with your goals, experience and dealbreakers. See where you’re a strong match, what’s missing and what to ask the recruiter.
- **Write a stronger résumé.** Turn your projects into a reusable collection of examples. Ask for a tailored bullet and see which facts support it.
- **Pick up where you left off.** Keep a progress note in chat or use the local dashboard to see what you applied for, which résumé you sent and what needs follow-up.

For example, if you’re choosing between a higher-paying job and one with more ownership, tell JobSnob which matters more. Ask it to explain what would change its recommendation.

## Get started with ChatGPT or Claude

**For a quick job review, use your browser.** There’s nothing to install.

1. Open the [chat starter](JobSnob_ChatGPT.md). Copy the file contents or download the raw file.
2. Start a new conversation in [ChatGPT](https://chatgpt.com/) or [Claude](https://claude.ai/). Paste the starter or attach the file.
3. Paste the full job description and send this message.

> Help me decide whether to apply. Ask me about my goals and one relevant project. Then show me my strongest match, my biggest gap and one résumé bullet I can back up. Don’t apply for me.

When you finish, say **“Save progress.”** Keep the note and attach it to your next chat. Chat scores are provisional. The note won’t automatically update a local tracker.

## Want a dashboard and application history?

Use **Codex or Claude Code** with a local folder. You’ll need Python 3.10 or newer. No server is required.

1. [Download the project ZIP](https://github.com/psab0226/jobsnob/archive/refs/heads/main.zip) and extract it to a private folder on your computer. **Already using JobSnob?** Back up your old folder and follow the [upgrade guide](guide/Upgrade.md) before setup.
2. Open the extracted folder containing `setup.py` in Codex or Claude Code. Ask Codex to read [AGENTS.md](AGENTS.md) or Claude Code to read [CLAUDE.md](CLAUDE.md).
3. Send this message and review any setup requests.

> Set up JobSnob for me. Guide me through my first job review, then show me my dashboard and what I should do next.

You can switch between Codex and Claude Code by opening the same folder. Close the previous session first. To move to a different computer, follow the [snapshot instructions](guide/Storage.md).

**Keep your search private.** Remove sensitive details before sharing material with an AI service. Keep your working folder, snapshots and completed questionnaire out of GitHub. Share the public project link instead.

[Full walkthrough and troubleshooting](User_Guide.md) · [Version 7 release notes](RELEASE_NOTES_v7.md) · [Archived v5 files](https://github.com/psab0226/jobsnob/tree/v5)
