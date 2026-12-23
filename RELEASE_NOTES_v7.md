# JobSnob v7 — Choose where to keep your tracker

JobSnob now works with Claude Code and Codex in one local folder. Regular ChatGPT and Claude chats can use the standalone starter and a portable progress note. No server is required.

## Changes since v5

- The v6 preview introduced shared onboarding, scoring, evidence and résumé workflows with separate platform instructions. Use the same private tracker when switching local assistants.
- Local SQLite remains the default. Save a checked .js7 snapshot to move your tracker, career files, application documents and working changes through a private synced folder. Never sync a live SQLite database. Use one writer and wait for synchronization.
- Carry a dated Markdown tracker between chats, or transfer a full snapshot when Python and file access are available. Chat scores remain provisional without independent checks.
- An optional single-applicant service stores snapshot versions in SQLite. Separate read and write credentials control access. Concurrent stale saves are rejected and require manual reconciliation.
- Optional read-only MCP tools expose tracker status and a preview of the next opening.

## Upgrade

Pause schedules and back up the entire old folder. Extract v7 alongside it. Follow guide/Upgrade.md before setup. If returning with a v7 snapshot instead, follow guide/Storage.md and restore before setup. Verify history, attachments, preferences and the dashboard before resuming work. Keep the old copy for rollback.

## Verification and limits

This build reconstructs the v7 design from the v6 preview. Synthetic checks covered both local host setups, a populated v6 upgrade, application outcomes after restore, conflict and corruption detection, loopback service access controls and local MCP messages. Live AI sessions, independent agents, cloud-provider synchronization and a production server deployment were not tested. Snapshots are unencrypted and limited to 128 MiB. Only share the original public package.
