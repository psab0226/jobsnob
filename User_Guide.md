# JobSnob · Claude Code, Codex and ChatGPT

*Be picky. It’s your career.*

**Which job is worth my time, and what evidence should I put on my résumé?** JobSnob helps you answer both questions. You get a shortlist with reasons, a tailored draft and a private record of what you sent. You decide whether to apply.

[See the project overview and FAQs](JobSnob_Overview.pdf) · [Read the text version](JobSnob_Overview.md) · [Open the optional questionnaire](JobSnob_Onboarding.html)

In [1.0.0](RELEASE_NOTES_1.0.0.md), start by pasting a posting. [Save a project story](guide/Stories.md) to reuse it across roles. [Carry your context forward](guide/Handoff.md) when you switch assistants. [LinkedIn](guide/LinkedIn.md) stays off unless you choose it.

> **Already using JobSnob?** Keep your old folder intact. Read the [upgrade instructions](guide/Upgrade.md) before running setup in the new folder.

## 1. Choose where to start

**Where should your tracker live?** For browser users, [deploy a private cloud dashboard](guide/Cloud_Deployment.md) with one separately provisioned database per applicant. Local browser hosting is planned for a later release. For existing local users, Keep SQLite on your computer by default, transfer a verified snapshot through your own synced folder, carry a progress note between chats or use the optional hosted database. [Storage and migration instructions](guide/Storage.md). No server is required. Restore an existing snapshot before setup.

| Your setup | What to do | What you get |
|---|---|---|
| ChatGPT or Claude in a browser | Upload or paste [the chat starter](JobSnob_ChatGPT.md) in a private chat | Guided intake, provisional job comparisons, résumé drafts, an interactive dashboard and a progress note you save |
| Codex on your computer | Open the extracted JobSnob folder locally and ask Codex to read AGENTS.md | Local SQLite tracker, dashboard and Python tools |
| Claude Desktop | Open Code in a local session, select JobSnob and ask it to read CLAUDE.md | The same local tools and tracker |

Send this message in your chosen environment.

> Set up this project as is. Guide me through my own job search, one step at a time.

**Browser handoff.** The private cloud dashboard lets you save confirmed status changes and read them back. Use the same signed-in Site in either host if browser access is available; otherwise copy its latest snapshot and progress note to the new chat. ChatGPT and Claude on the web can’t access your local JobSnob profile or see each other’s updates automatically. When switching, bring your latest progress note and any résumé files you need. Review changes before adding them to your local tracker.

**Regular chat users** can start with one posting and an example of their work. Say “Show my dashboard” to open a native interactive view where supported: search, sort, filter, inspect jobs, review notifications and stage status changes. The browser inbox is on by default; scheduled reminders/digests are optional and require host support and owner confirmation. Confirm the exported change patch in chat to update your tracker. The [portable HTML dashboard](guide/Browser_Dashboard.html) works in an ordinary browser with no server. If interactive rendering is unavailable, the inline Markdown view remains the fallback. It reflects the current chat and latest supplied progress note, not a live database or website unless you deploy the private cloud dashboard. Say “Save progress” and keep the note for the next chat. Attach that note in ChatGPT or Claude and ask for the dashboard again. Local users can attach their generated Dashboard.html for a read-only snapshot, not synchronization. The rest of this guide describes local mode.

**Local users** should review installation requests. Use one private folder, one active writer and one scheduler. Verify independent reviewers, browser access, PDF generation and schedules separately. [See platform setup and switching](platforms/Hosts.md). No job account is required to begin.

## 2. Tell your assistant what a good job looks like

Answer a few questions in chat, or use the [offline questionnaire](JobSnob_Onboarding.html). Before closing the worksheet, download `My_Job_Search_Profile.md`. After setup, put it in `Private/Career/` and ask your assistant to review the proposed settings with you. The worksheet grants no permissions.

| What to bring | What the assistant should help you decide |
|---|---|
| A workday you enjoyed, a task you want to avoid and something you want to learn | Which kinds of work to look for, even if you have no title in mind |
| Locations, work rights, travel, pay and schedule requirements | Which conditions rule a job out and which are negotiable |
| One project, your contribution and what changed | Your first entry in the **Master Experience Inventory**, a reusable collection of verified examples across your career |
| Past applications and jobs you declined | Which openings to keep out of the shortlist and which need a duplicate check |
| Two jobs you like and one you would skip | Whether the ranking reflects your priorities. The assistant can use fictional comparisons if you have no examples. |
| A template you like, the job country and application language | How to present your experience and which details must stay fixed |

Start with one example. Check dates, ownership and results before confirming. Your original résumé changes only with your approval.

## 3. Try one real job

Paste the complete posting with the second message.

| Say this | Look for this result |
|---|---|
| “Open my dashboard and tell me what works, what is untested and what needs access.” | An interactive dashboard in browser chat where supported (inline Markdown fallback), or the generated HTML dashboard in local mode. An empty list is normal before your first job. |
| “Add this job. Explain the strongest match, the biggest gap and why it ranks here. Do not apply.” | One opening with a score and an independent check, or a specific reason it is pending. |
| “Here’s the same posting again. Check whether I already have it.” | Still one opening. If the job appeared on a second website, the tracker can retain both links. |
| “Show me one tailored bullet and the evidence behind it. Then give me the recruiter’s and hiring manager’s concerns.” | A supported rewrite and simulated feedback. Nobody at the company is contacted. |

**A good first run ends with one tracked decision.** You can stop here. When you return, open the same folder and ask “What’s next, and what needs my input?”

## Already have a list of saved jobs?

Ask your local assistant to “Pick five jobs to read first and show me who just missed the cut.” Bring up to 1,000 postings in a CSV or JSON file. Include full descriptions and mark complete ones with `full=true`. A folder of links alone won’t give JobSnob enough detail.

**Personal comparison.** Tell your assistant what you want to do, own and learn, which sectors interest you and what fits your life. Ask for a provisional fit score and a separate career score backed by examples. Your assistant assesses the work and checks hard limits. The tool calculates the weighted ranking. Ask which roles remain unassessed.

**Optional phrase scan.** Confirm the title phrases, goals, project examples and exact limits to check. The phrase scan gives up to 45 points for experience and 35 for career direction. Check the ties and any missing details. A phrase match can miss a synonym or overlook a requirement. Your tracker stays unchanged until you choose jobs to import. [See the file format and example](guide/Shortlist.md).

**Shortcuts.** In Claude Code, use `/setup`, `/shortlist`, `/tailor`, `/track` or `/insights`. In Codex, use the same names with a dollar sign, such as `$shortlist`. Plain language works if the skills are unavailable.

## How full review works

The assistant checks past applications and mandatory requirements first. Missing evidence about a required qualification keeps a role pending. It should tell you what would resolve the uncertainty.

The default priority score combines **45% experience fit, 35% career goals, 10% hiring feasibility, 5% pay and 5% urgency**. A separate reviewer checks the job against your evidence without seeing the first score. Its rating helps catch disagreements and adds no points. Résumé quality is assessed separately after drafting.

If two otherwise identical jobs score 9/10 and 5/10 on career goals, the first leads by **1.40 points** because goals carry 35% of the score. Ask your assistant to preview any change to your weights. Affected jobs may need reassessment. Previous scores stay in your history.

## Change your setup later

| You want to… | Try saying… |
|---|---|
| Replace LinkedIn or use a different website | “Try my chosen employer sites. Test one new job and one duplicate. Keep my history and ask before switching off the old checks.” |
| Set up automatic intake | “Check these sources on Friday mornings in my time zone. Show me the access and usage needed, when the tracker will refresh and how to verify the first run.” |
| Apply in another country | “Check this employer’s instructions and current local guidance. Show your sources and a sample before changing my template.” |
| Add missing experience | “I also trained the new team. Ask me what I personally did, add the confirmed example to my inventory and revisit affected openings.” |
| Reduce usage | “Show my current limits. Propose a smaller batch and fewer research checks. Keep independent review.” |
| Review a hold | “Open my notification inbox. Why is this job on hold, and what would let us revisit it?” |

### Where do new jobs come from?

Start by pasting a posting. Optional sources include websites, alerts, CSV or JSON exports and employer feeds. A scheduled search collects openings. A separate refresh checks duplicates and updates the tracker. Ask which sources were checked, how many jobs were added and what failed.

Sign in yourself in the browser available to your session. Never paste credentials into chat. Reading a site, saving leads locally, editing a saved list and scheduling checks are separate permissions. Verify scheduled access separately. Local tasks need the app open and computer awake.

### What happens when I tailor a résumé?

The assistant checks each posting. With web access it researches local guidance for your profession and language on first use and when due, every 90 days by default. You can request a check each time or lock your choices. Review the dated sources before approving material changes.

Choose Clear, Classic or a custom layout based on a reference you supply. The built-in flexible renderer supports text PDFs on A4 or Letter, one to three pages and optional links. A LinkedIn URL is optional even if you source jobs there. Exact visual reproduction, some scripts and formats such as DOCX may require another tool.

A writer drafts from verified examples. A separate AI reviewer checks the draft from recruiter, hiring manager and applicant perspectives. Review stops on a pass, a repeated blocker or your limit of **two rounds by default**. Unresolved drafts stay pending.

**You approve twice.** First approve the wording for PDF creation. Before anything is sent, review the exact destination, account, files, answers and consent selections. Sending requires a separate, explicit decision. Scheduled tasks never submit applications. Only a confirmed submission or your report should move a job to Applied.

## If something looks wrong

| What you see | What to do |
|---|---|
| No local Code option | Check [Claude Desktop access](https://code.claude.com/docs/en/desktop). You can complete the questionnaire separately. |
| Setup asks for software | Ask your assistant to check Python 3.10+, SQLite 3.38+ with JSON and FTS5, and the PDF dependencies in `requirements.txt`. It can use a project environment. The tracker can work while PDF setup is pending. |
| The independent check is pending | Reopen the same folder in a fresh local session. Ask your assistant to test the job reviewer, writer and résumé reviewer. A missing check cannot be replaced with a self-review. |
| A job is missing | Ask your assistant to check Pending, holds, prior decisions and applications, then verify the latest refresh. A failed source check does not establish that there are no jobs. |
| A schedule appears idle | Check its next run, time zone, folder permissions and sign-in. [See local scheduling requirements](https://code.claude.com/docs/en/desktop-scheduled-tasks). |
| The dashboard looks empty after you return | Verify the folder and existing database before creating anything. Ask your assistant to check the tracker and refresh `Private/Dashboard.html`. |
| A usage limit is reached | Pause or lower the workload. The limits help plan work and cannot measure your account’s final bill. Required checks still apply. |

## Keep your working copy private

Run `python tools/jobsnob_home.py` from the JobSnob folder to see your account’s external `Private/` folder. Use that path for your questionnaire, career files, applications and backups. [See storage and migration](guide/Storage.md). The assistant can process information you provide through its service. The package does not encrypt the local folder. Protect it with your device controls. Back up the **entire private folder** because a database checkpoint alone omits attachments and career files.

**Share only the original ZIP.** Keep the completed questionnaire, private dashboard, application documents and working folder to yourself. A new user supplies their own profile, connections and permissions.

## Reference guides

[Design decisions](guide/Design_Decisions.md) · [Onboarding](guide/Onboarding.md) · [Experience inventory](guide/Inventory_Template.md) · [Screening and review](guide/Screening.md) · [Job sources](guide/Sources.md) · [Schedules](guide/Schedules.md) · [Country and layout guidance](guide/Markets.md) · [Upgrade](guide/Upgrade.md) · [QA and limits](guide/QA.md)

Release 1.0.0 · One applicant per private cloud database or local installation

