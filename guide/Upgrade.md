# Update JobSnob without losing progress

Check the [latest stable release](https://github.com/psab0226/jobsnob/releases/latest) and its notes. Upgrading never changes your private data or project instructions without your approval.

## Browser-only ChatGPT / Claude project

Keep the newest private progress JSON (or your prior dated note and dashboard export), preferences and approved résumé copies privately. Review the new [simple project starter](../JobSnob_Simple_Start.md) and update the project instructions if you want the new workflow. Reattach the latest progress JSON or note and reconcile staged decisions and newer application events. A past chat's output is not an automatically synchronized tracker.

## Local Codex / Claude Code

1. Pause the old writer and any scheduled jobs. Record active tasks and run the installed health/check command.
2. Back up the complete private folder, including resumes, inventory, applications, approval history and SQLite database. Do not rely on a database-only backup.
3. Extract the new release in a **new code directory**; keep the old checkout for rollback. Run `python tools/jobsnob_home.py` to confirm the current private location.
4. For an older in-repository Private folder, follow the existing `tools/upgrade.py` migration procedure only on a disposable copy after confirming the source. Never copy a different applicant's profile.
5. Run setup for the chosen host, followed by `python tools/manage.py health`, `python tools/jobs.py check`, and any relevant job history checks. Confirm original resumes, approvals, past outcomes, preferences and reviewer/source capabilities before resuming work.
6. Enable only previously approved tasks after confirming a single active writer. If rolling back after new changes, reconcile events first rather than overwriting newer history.

## Managed application and Pass feedback update

Keep prior decisions and attempts intact. Do not treat legacy Pass notes as confirmed feedback events until their exact opening and applicant reason are verified. Preserve the current preference journal and active application gates in the same private export; run the validators against current inputs. Changed rules require refreshed JD review; incomplete or stale managed runs stay blocked. Already-started submissions must be reconciled, never retried. See [Application Gates](Application_Gates.md) and [Preference Feedback](Preference_Feedback.md).

## From older optional hosted versions

Earlier published versions could use a private cloud Site. **The local-first project does not automatically migrate that Site or its data.** Keep your existing hosted installation on its original version until you have a verified private export and explicitly choose a supported local/portable migration. Never replace a working tracker, disclose its credentials, or assume an old server snapshot is current.

For other historical version-specific changes, consult that release's original notes. They remain available for audit and rollback; they do not describe newly supported hosting features.
