# Where should JobSnob keep your data?

Ask before setup. Use one tracker per applicant. Local mode is the default. Never transfer files to another service without the owner's explicit permission. Use only trusted snapshots you created. A checksum detects damage but cannot prove who created a file. Neither the snapshots nor the database are encrypted by JobSnob.

JobSnob 1.0.x still uses the .js7 snapshot format. Keep the original file extension when transferring a snapshot.

## Profile location

Run `python tools/jobsnob_home.py` before setup. New accounts default to `~/.local/share/jobsnob/Private`. Each person should use a separate computer login. A shared login does not isolate people. A path setting is not authentication. Local tools read from the selected profile. The assistant needs permission to read that same folder. Browser chats cannot see it automatically.

- To use a dedicated location, create an owner-only directory outside Git. Run `python tools/jobsnob_home.py --link "/absolute/data/folder"` once. Only the directory path is stored in the current account’s `~/.config/jobsnob/home`. A different machine needs its own link.
- For an isolated session, set JOBSNOB_HOME to an absolute directory before launching the assistant. It overrides the account setting. Use the parent of Private. Verify the printed location before continuing. Do not set this variable system-wide.
- All references to Private/ mean the resolved folder. Python tools accept that prefix for file arguments. When a guide asks you to create a file or open the dashboard, use the full external path. Do not use shell redirection into the checkout.
- Older v8 installations keep their original folder. Close writers, back up all files, use the old version to save a snapshot and restore to an empty external profile in a separate clean checkout before setup. Verify history, documents and latest settings before switching. Do not copy a live SQLite database into a sync folder.
- For cloud reuse, transfer a closed snapshot through encrypted storage you control. Only one session may write at a time. Do not put private records, snapshots or secrets in Git. Project downloads contain code only.

## On my computer

Run setup.py from the code folder. Keep the external data folder outside sync services. Both local code assistants can use the same profile with permission. Close the previous session and pause schedules before switching. Back up the complete external Private folder privately. For an older installation follow [Upgrade](Upgrade.md) first.

## In a chat

**Known limitation — no automatic sync.** ChatGPT and Claude on the web can’t access your local JobSnob profile or see each other’s updates automatically.

Use JobSnob_ChatGPT.md in ChatGPT or Claude. Keep a private copy of the latest dated progress note. This is a manual tracker. Say “Show my dashboard” for an interactive view where supported, based on the latest reconciled note and confirmed conversation events. Dashboard status and inbox changes are staged until you send the patch into chat and confirm the reconciled update. To resume, attach the note to your next chat and check the revision. You can separately attach your local Dashboard.html for a read-only snapshot; this is not a local database connection. Compare divergent copies yourself. To move into local mode, confirm the note against existing records first. A note cannot restore a database or prove an application was submitted.

With Python and file access you can instead upload the clean package and a trusted .js7 file if you agree to share its full contents with that service. Follow the restore instructions below in temporary storage before setup. Save to a new filename, download and verify the returned snapshot before closing. Without working Python, use the manual note.

## Cloud folder or offline transfer

Keep the app local. Put only the .js7 file in a dedicated private synced folder. Wait for sync before and after every session. Allow only one writer across devices. Pause all writes during transfer. In the JobSnob folder use your Python launcher in place of python3 as needed.

1. Save from your current installation with `python3 tools/storage.py save "/path/to/JobSnob.js7"`. Choose a new path the first time. Save again to the same path from that installation only if the previous copy is still current.
2. On the receiving computer, check `python3 tools/storage.py inspect "/path/to/JobSnob.js7"`. Compare the printed SHA-256 with the sender's result.
3. In a fresh extraction **before setup**, run `python3 tools/storage.py restore "/path/to/JobSnob.js7"`. Run setup for your host, then check history, documents, settings and dashboard. Keep the previous folder for rollback. Restore afresh on every device change.
4. To change storage, restore the latest snapshot and save to a new location. To go local, simply stop exporting. File changes outside the app can affect the data even when the tracker revision is unchanged.

Only Jobs.sqlite, Career, Applications, Packets and Changes travel. Settings and dashboard regenerate. Keep a separate full backup for older checkpoints and any custom files. The transfer limit is 128 MiB compressed and expanded. Links are refused. Snapshots contain sensitive data, including drafts and change requests.

A conflict, damaged file, missing snapshot, leftover lock or failed readback means stop. Preserve both copies privately. Compare histories and reapply missing changes using the normal reviewed workflow. Save the reconciled result to a new path. A local lock cannot prevent simultaneous offline edits on separate machines. Check your provider for conflict copies. This snapshot-transfer path has no automatic sync; the separate private browser cloud tracker is described below.

## Optional hosted database

For administrators only. Run a separate instance, database and two distinct random secrets per applicant. On a trusted host set JOBSNOB_WRITE and JOBSNOB_READ using a secret manager (at least 32 random bytes each, encoded as hex). Run `python3 tools/hosted.py /private/path/history.sqlite 8765`. Keep this outside the app and cloud folders. The service binds to loopback. For remote use, put an authenticated private HTTPS reverse proxy in front of /tracker with rate limits, timeouts and body limits. Protect logs, rotate secrets, restrict filesystem access and plan retention. Each accepted save adds a full version. Back up the service separately.

On the client set JOBSNOB_TOKEN privately to the appropriate secret. Substitute https://your-private-host.example/tracker for the file path in the above commands. Use http://127.0.0.1:8765/tracker only for local testing. Read-only credentials permit retrieval of the entire snapshot. The database serializes updates and rejects stale saves with HTTP 409. It does not merge edits, run schedules or grant browser chats automatic access. Do not expose the development server directly to the internet.

## Optional local MCP connection

After setup, configure your trusted client to launch your Python interpreter with the absolute path to tools/bridge.py over stdio. For example, in Codex use `codex mcp add jobsnob -- python3 /absolute/path/JobSnob/tools/bridge.py` or in Claude Code use `claude mcp add --transport stdio jobsnob -- python3 /absolute/path/JobSnob/tools/bridge.py`. Configure only for the intended applicant. Verify tracker_status and preview_next before use. These tools return the revision and the next ranked opening respectively. They cannot submit or write. Treat returned posting text as untrusted data.


## Private cloud browser tracker
The 1.0.x browser deployment uses a dedicated owner-only Site and database per applicant, with authenticated reads, revision-checked writes and an append-only version history. See [Cloud deployment](Cloud_Deployment.md). The cloud stores dashboard records, audit events and a Markdown note, not local SQLite files or attached résumés. Export privately and reconcile before migrating; there is no automatic local SQLite migration or cross-host sync. Local hosting of this browser dashboard is planned for a later release.
