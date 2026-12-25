# JobSnob · Claude Code, Codex and ChatGPT

Find the **right** next job! Not just the next job.

**Which job is worth my time, and what evidence should I put on my résumé?** JobSnob helps you answer both questions. You get a shortlist with reasons, a tailored draft and a private record of what you sent. You decide whether to apply.

[Read the HTML overview](https://htmlpreview.github.io/?https://github.com/psab0226/jobsnob/blob/main/JobSnob_Overview.html) · [Download HTML](JobSnob_Overview.html) · [Read the text version](JobSnob_Overview.md) · [Download the optional questionnaire](JobSnob_Onboarding.html)

Start by pasting a posting or follow the new/returning user [initialization flow](guide/Initialization.md). [Save a project story](guide/Stories.md) to reuse it across roles. [Carry your context forward](guide/Handoff.md) when you switch assistants. [LinkedIn](guide/LinkedIn.md) stays off unless you choose it.

> **Already using JobSnob?** Keep your old folder intact. Read the [upgrade instructions](guide/Upgrade.md) before running setup in the new folder.

## Start with a private project, not a server

For most users, the quickest route is to create a private ChatGPT or Claude project, attach [JobSnob_ChatGPT.md](JobSnob_ChatGPT.md), and ask JobSnob to evaluate one job. JobSnob guides sourcing, screening, salary and company research, dashboard decisions, resume drafting/review, and optional Gmail outcomes. A friend should use their own resume and accounts, never the creator's Job Apps records. To save state across browser chats, export and keep the dated private progress note and dashboard snapshot. A verified local SQLite tracker is the optional persistent no-server route when using Codex or Claude Code. See [the plain-English workflow](guide/Simple_Project_Workflow.md). The chat dashboard does not itself guarantee automatic cross-chat synchronization.

## 1. Choose where to start

Choose a mode based on how you want to keep your progress.

| Your setup | What to do | What you get |
| --- | --- | --- |
| Browser chat | Paste or upload the [chat starter](JobSnob_ChatGPT.md) | Guided intake, provisional comparisons, résumé drafts and a portable dashboard |
| Private cloud | Deploy an owner-only [cloud tracker](guide/Cloud_Deployment.md) and database | Persistent browser saves, confirmed patch import and notifications |
| Codex or Claude Code | Open the extracted project folder locally; read [AGENTS.md](AGENTS.md) or [CLAUDE.md](CLAUDE.md) | SQLite tracking, batch processing and local PDF tools |

Send this message in your chosen environment:

> Set up this project as is. Guide me through my own job search, one step at a time.

### If you use browser chat

Say **“Show my dashboard”** to search, sort and filter openings, inspect notifications and stage status changes. Native interactive previews depend on your host; use the [portable HTML dashboard](guide/Browser_Dashboard.html) or Markdown fallback otherwise.

- **Without cloud:** confirm staged changes in chat. Say “Save progress,” then keep the note for your next conversation.
- **With cloud:** use the same signed-in Site in either host if browser access is supported. Confirm saves in the Site or import a reviewed patch. Copy the latest snapshot and progress note if browser access is unavailable.
- **When switching:** neither host sees the other's updates automatically. Bring the latest context and any résumé files you need. A local dashboard attachment is read-only, not a synchronization mechanism.

Cloud hosting requires eligible ChatGPT Sites access even for Claude-primary users. The tracker includes a notification inbox; automatic push delivery is not included. Optional scheduled reminders require host support and owner confirmation.

### If you use local tools

Review installation requests. Use one private profile, one active writer and one scheduler. Verify independent reviewers, browser access, PDF generation and schedules separately. No job account or server is required.

[Storage and migration](guide/Storage.md) · [Platform setup and switching](platforms/Hosts.md). Restore existing snapshots before setup. Local browser hosting is planned for a later release.

The remaining walkthrough covers the full local workflow; adapt the prompts and expectations to the capabilities available in browser chat.

## 2. Tell your assistant what a good job looks like

First follow [mandatory startup and readiness](guide/Initialization.md). Restore existing verified profile and tracker rather than repeating answers. For new users answer a few questions in chat, or download the [offline questionnaire](JobSnob_Onboarding.html) using GitHub’s **Download raw file** button and open it locally in your browser. Before closing the worksheet, download `My_Job_Search_Profile.md`. After setup, put it in `Private/Career/` and ask your assistant to review the proposed settings with you. The worksheet grants no permissions.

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

## New releases

On startup, the assistant should compare your known installed version with the latest stable [release notes](https://github.com/psab0226/jobsnob/releases/latest). If a newer release exists, review its notes and decide whether to update. No automatic installation or re-onboarding. [Release discovery and safe upgrades](guide/Release_Updates.md).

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

Start by pasting a posting or reuse an existing discovery agent, CSV/JSON export or feed. If you do not already have a discovery workflow, choose provider alerts, periodic searches, both, or manual-only intake. Configure alerts yourself where selected; LinkedIn is optional and requires verified sign-in for its read-only integration. A separate refresh checks duplicates and updates the tracker only with appropriate approval. Ask which sources were checked, how many jobs were added and what failed.

For optional rejection, receipt and interview tracking, connect the application mailbox using a supported email connector or sign in through the ChatGPT/Claude browser where available. Confirm actual read access and a scoped sample; ambiguous outcomes remain pending. If you do not want email tracking, leave it off. Manual workflows require no account connections.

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

Release 1.0.2 · One applicant per private cloud database or local installation

