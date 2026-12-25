# JobSnob storage — one private tracker or a portable note

**Default for ordinary ChatGPT/Claude projects:** one current private progress JSON (plus optional readable summary). This needs no server, local installation or Site provisioning. The user keeps the export to continue in another conversation. A chat dashboard is not a persistent database; report **Exported, not synced**.

**Optional local persistent mode:** a single private SQLite tracker on the user's own computer, accessible to a supported local assistant such as Codex or Claude Code. No hosted service is necessary.

## Local SQLite

Run `python tools/jobsnob_home.py` from the clean checkout to discover the currently selected private folder. The default is `~/.local/share/jobsnob/Private`. Keep private files **outside** the public Git repository. Each user needs their own OS account and private folder; a path does not replace OS access controls.

To use a specific private location, use `python tools/jobsnob_home.py --link "/absolute/data/folder"`. For isolated sessions, set `JOBSNOB_HOME` to an absolute private parent directory only for that process. Verify the resolved location before setup. Never search another person's folders.

Run `python setup.py --host codex` or `python setup.py --host claude` as applicable, then `python tools/manage.py health` and `python tools/jobs.py check`. Restore an existing tracker before setup, never initialize a competing one. Verify revision and application history after every update.

Only one authorized writer may edit the tracker at once. Keep regular private backups. Do not edit or live-share a SQLite file from a synced folder. The local CLI supports export and restore through `tools/storage.py`; preserve the expected `.js7` format when moving a closed snapshot, verify SHA-256, restore into a fresh private folder and check the complete history. Do not silently overwrite a source backup or discard divergent edits.

## ChatGPT and Claude browser projects

They can use the same reusable instructions and project-specific uploaded materials, but **cannot automatically read each other's local files or synchronize progress**. At the end of a session provide one current private progress JSON following the [dashboard contract](Browser_Dashboard.md), retaining the full profile, permissions, evidence inventory, openings, decisions, attempts, follow-ups and pending actions. User keeps/reattaches that one file. The standalone dashboard can reopen it and export a newer staged version. If the host allows saving to private project sources, offer to replace the previous source with this file with approval; verify the actual saved version where tools permit. Otherwise manual reattachment is required. Do not imply automatic synchronization. Keep the previous file privately until the new one is verified. Do not include credentials.

When switching assistants, compare the latest notes and versions. Do not create a new tracker if an existing one is available. When current state cannot be verified, continue only independent public research and clearly mark the result **Not saved**.

## Security

Do not put résumés, application histories, employer correspondence, credentials, private records or unreviewed imports in the public repository. Never collect logins or API keys in chat. A GitHub repository contains reusable source, not personal data.

No managed cloud database, ChatGPT Sites worker, server hosting, remote token exchange or automatic cross-device synchronization is part of this local-first distribution. Historical release notes may describe older optional hosting modes; they are retained only to document previous versions.
