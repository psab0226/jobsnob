# Dashboard for ChatGPT, Claude and local mode

The dashboard is a way to **review decisions**. In a browser-only ChatGPT/Claude project it is a preview of the user's latest supplied private progress note or exported snapshot; **it does not write to an unseen database**.

Use a native interactive view where supported or the standalone [Browser_Dashboard.html](Browser_Dashboard.html) for local display. In GitHub, open this file and click **Download raw file**, then open the saved `.html` locally in a browser. Do not rely on HTMLPreview or expect GitHub to execute HTML; those services may display errors or source text. This page contains its own styles and scripts and works offline. Load a trusted private JSON snapshot when asked. Markdown/table rendering is an acceptable fallback when a visual control is unavailable.

## What it shows

A shortlist with company, exact role, location, career/experience fit, priority if actually evaluated, application history, holds, source links and next actions. Let the user select **Interested**, **More research**, **On hold**, **Pass**, **Applied**, **Interview** and **Rejected by employer**; preserve attempt histories rather than overwriting earlier events.

Each change in the standalone dashboard is staged as a patch, not immediately saved to any live tracker. Export the patch and reconcile it with the current private progress note or the locally connected database under the owner's approval and revision checks. The user must keep the resulting private export. Never claim that a click or stage action updated another conversation's state.

For **Pass**, capture why that specific role does not appeal; group recurring verified reasons into proposed screening rules for approval. An employer rejection updates only an application attempt and does not affect future company fit.

Notifications, due holds and follow-ups can be represented in the private snapshot. They are not automatic push alerts or verified scheduled delivery. Unknown counts, missing sources or stale exports must be labeled.

## Fictional QA

With a fictional snapshot, load a new eligible opening, an unresolved opening and a held opening. Confirm the display, status staging, submission/interview events, search/filter, export, responsive layout and absence of external network requests. Reload the exported snapshot and check IDs and counts are stable. Test that a malformed or stale patch cannot silently change an application or clear a hold.

The standalone dashboard is not the storage engine. For persistent local storage, use [Operations](Operations.md) and the private SQLite tracker.
