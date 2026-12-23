# Release discovery and safe updates

Official stable channel: [latest published release and notes](https://github.com/psab0226/jobsnob/releases/latest). All public release announcements must have a GitHub Release with a matching semantic version tag and complete notes describing changes, compatibility and upgrade/rollback guidance. Drafts, release candidates and commits on main are not user updates.

## User experience

At each new or resumed JobSnob session, check the installed package VERSION or the version in the user's attached starter against the latest published stable GitHub Release. The Python-capable host runs `python -B tools/release_status.py` once per session unless the user opts out. Without Python, read the official latest release page via permitted browsing, compare numeric semantic versions, and link the exact verified release notes. If the user has no known installed version or network access cannot be verified, say so; never claim they are current. Do not send the user's profile, tracker, preferences or credentials to GitHub.

If a newer stable version exists, show an informational notice once per session:
- Installed version and available stable version.
- A concise summary from the real release notes, and a link to the exact release tag's notes.
- Compatibility or migration caveats, and a choice to continue using the existing version or upgrade.
- No installation, background job, update of project instructions, or migration without explicit user approval.

A candidate newer than stable is not a reason to downgrade or install. No notice for a matching version; report current only after a verified check. Do not interrupt an ongoing write or application. A failed check is nonblocking for ordinary job review; tell the user update availability is unverified. `--offline` disables the public request; `--manifest` compares separately verified release metadata without network access.

## Dashboard and optional push

The local/offline and cloud dashboard template displays its own package version and a manual Release notes link. The standalone HTML makes no automatic network requests. On an existing older dashboard the new footer/header cannot appear until the user upgrades. Chat startup is the automatic discovery surface, not a guarantee of proactive push while a user is away. Users can optionally choose GitHub's own repository Watch > Custom > Releases notifications. Do not change their notification settings for them. Scheduled digest checks, if requested, require separate supported host setup and a tested delivery path. Existing releases before 1.1.0 did not include the automatic startup check. For their first upgrade, use the official release link or opt in to GitHub release notifications; JobSnob cannot retroactively send a notification into an unchanged older installation.

## Upgrade

Follow [Upgrade](Upgrade.md), preserve the original code folder, back up the external private profile, and verify existing data/revision, approved preferences, history and chosen source permissions after upgrading. Pause and reconcile active schedulers to avoid duplicates. Never restart completed onboarding solely because a version changed. If a compatibility check fails, stop and preserve rollback. No update check changes applicant records.
