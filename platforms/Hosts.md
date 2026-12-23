# Selecting a host

Use the same computer login and confirm both assistants resolve the same external profile with `python tools/jobsnob_home.py`. The two local routes use the same Python commands and Private/Jobs.sqlite. Stop other writers, including schedules, before changing sessions. A cloud clone or a new checkout does not contain your private state.

| Environment | Entry | First installation | Role definitions |
|---|---|---|---|
| Claude Code, local | CLAUDE.md | python3 setup.py --host claude | .claude/agents and .claude/skills |
| Codex, local with folder access | AGENTS.md | python3 setup.py --host codex | .codex/agents and .agents/skills |
| ChatGPT or Claude conversation | JobSnob_ChatGPT.md | Paste or attach the text and ask to start | Portable note, or a snapshot with Python and file access. See [storage](../guide/Storage.md) |

Both local sets ship prebuilt. The host option repairs missing files only for that host. Without an option, setup checks both. Keep custom versions separately. Setup stops if a generated file has changed. Each adapter translates the shared assignments from guide/Definitions. Changes to those sources need regenerated outputs before distribution.

After switching local hosts, ask the assistant to run python3 tools/manage.py health, python3 tools/jobs.py check and python3 tools/jobs.py notices. Check the same revision, open applications and settings. Verify that the four definitions for this host match. Reopen the workspace if needed. Check permissions and test real role calls independently before relying on them. Codex roles inherit session permissions. Read-only instructions alone do not enforce isolation. Require a fresh context, only the neutral packet and a read-only execution boundary for each role. If unavailable, keep the review pending. Never log a simulated call.

Check browser access, PDF dependencies, task scheduling and credentials separately in each environment. A local Claude Desktop task needs the machine awake and the app open. For Codex check the automation's actual working directory and access. Use only the original local folder for writes. If unsupported, run on demand. Never enable a second scheduler for the same source. No local setup creates a hosted database or connects to another account.

[Claude Code](https://code.claude.com/docs/en/desktop) · [Codex project instructions](https://developers.openai.com/codex/guides/agents-md/) · [Codex agents](https://developers.openai.com/codex/subagents/)


## Cloud browser dashboard
Use [Cloud deployment](../guide/Cloud_Deployment.md) for one private cloud database per browser user. Provider eligibility and authenticated browser access are prerequisites. A Claude or ChatGPT conversation without such access can use the same exported JSON and progress note manually. Do not confuse a native artifact with persistent cloud storage. ChatGPT project-only memory disabled cloud Work in live acceptance testing; validate access in the actual conversation. A private default-memory project passed full provisioning with explicit data boundaries. Where cloud tools are unavailable, offer confirmed portable/local mode; never change memory settings or assume access to unrelated private context.
