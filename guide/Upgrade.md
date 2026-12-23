# Update without losing your work

Check [the latest published stable release and its notes](https://github.com/psab0226/jobsnob/releases/latest) using [release awareness](Release_Updates.md). No auto-upgrade or downgrade.

**Returning user** — Keep the old folder intact. Use only your own installation. Do not send the old folder to anyone.

If your profile is already external, verify its location with `python tools/jobsnob_home.py`, back it up and reuse it. Skip the copy in step 3. For an older in-project Private folder, follow all five steps in a separate checkout.

1. Pause the old scheduled tasks and finish any running writes. Record which tasks were enabled. Use the old project's check and checkpoint. Back up the entire old folder in a private location. Its database backup alone omits career files and attachments.
2. Unzip the new package beside the old one. Before setup, open the new project and say “Upgrade from my old local JobSnob folder. Keep the old copy for rollback.” Confirm the source path and permission. A routine first installation does not need an upgrade.
3. The assistant should verify the folder and run `python tools/upgrade.py "/path/to/old/JobSnob" --confirmed` from the empty new project. This copies Private to a temporary location, checks files and database, migrates the copy and publishes it to the external profile selected by [your account](Storage.md#profile-location) only after validation. An existing target, unrecognized schema, symlinks or unresolved transactions stop the copy. Never delete private data to make an upgrade work.
4. Run setup.py and the health check. Verify original files, prior outcomes, settings, approvals, evidence and dashboard. Version 4 installations used a free-form profile. Read their old preferences and career files, confirm the new settings, then reassess prior active openings before ranking. They start Pending because legacy scores lacked independent job review. Historical scores and attachments remain intact. Custom agent definitions or code outside Private require manual review. Never replace new rules with old ones automatically.
5. Confirm schedules on the new folder. Reauthorize only previously chosen features. Verify a single active scheduler. Keep the old folder read-only. To roll back before any new activity, pause the new tasks and reopen the old folder. After new activity, first reconcile changes with the owner to prevent loss or duplicate applications.

Supported sources include the previous local package with schema 1 and this release with schema 2. A hosted personal project, arbitrary SQLite file or someone else's data is never an upgrade source.


## Browser cloud mode
Existing local installations are unchanged by 1.0.0. To adopt cloud mode, create a separate owner-only Site and D1 database, then reconcile a complete dashboard export and portable note before importing. Keep your original local profile and attachments; cloud mode does not replace or automatically migrate the SQLite database. See [Cloud deployment](Cloud_Deployment.md).

## 1.0.x documentation patches

No storage or dashboard protocol migration is required for the 1.0.1 or 1.0.2 patches. Existing installations and private cloud data remain compatible. You can keep using 1.0.0 with the updated guides, or update package files after a private backup.

## 1.1.0 upgrade

No local SQLite or cloud tracker schema migration is required. Back up your current package and private snapshot/profile; use a separate new code folder or version-matched private project/starter. Reuse the verified existing tracker and confirmed settings. An existing cloud Site can remain on its current compatible API until its owner explicitly upgrades it. Check health, revision, permissions, existing records, and schedule continuity before resuming. Do not re-run completed onboarding or create another tracker. For rollback, restore the old code/starter, never overwrite newer private tracker records with an old snapshot.

## 1.2.0 upgrade

No storage schema migration is required. Keep your existing verified tracker and confirmed preferences. Reuse existing discovery feeds and schedules; enable new sources or optional outcome-mail tracking only with separate consent and a successful read test. Do not duplicate discovery or reset history. Cloud deployments remain on their installed version until explicitly upgraded.
