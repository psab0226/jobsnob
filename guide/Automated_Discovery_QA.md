# Automated discovery-to-tracker acceptance

**Status:** Candidate implementation on PR #1. The isolated CI harness can test the real JobSnob Worker and browser with fictional users; real ChatGPT Sites authentication and an externally scheduled import are independent release blockers until observed.

## Architecture and trade-offs

Retain one authoritative tracker per applicant. The public repository contains code only. Discovery prepares a `jobsnob.discovery.v1` batch; the existing owner-scoped JobSnob cloud worker performs the one transaction, deduplication, idempotent receipt, and live readback. Leads without completed screening and independent review remain pending and unranked. Never write a second tracker or use a legacy database export as live data.

| Design | Benefit | Trade-off |
| --- | --- | --- |
| Same-origin, authenticated import into existing Site | No new hosted ingestion service, one DB and revision history | An assistant without authenticated Site access cannot write directly |
| Reviewable JSON import from ChatGPT/Claude | Works when cloud/browser tools vary across hosts | Requires one user confirmation for the batch; not automatic |
| Trusted scheduled writer using the same importer | Avoids duplicate writers and enables autonomous delivery | Requires real recurring host dispatch, owner-scoped authentication and readback |
| CI local QA server with synthetic identities | Fast, repeatable, never touches private records | Does **not** verify ChatGPT Sites audience or session authentication |
| Dedicated private QA Site with two fictional identities | Tests actual Sites runtime, owner-only access and D1 | Requires a separate eligible Site and an isolated trusted QA runner |

## Automatic PR regression (no browser login)

`.github/workflows/release-qa.yml` runs `python -B tools/release_qa.py --browser`. Its new `tests/discovery_cloud_e2e.cjs`:

1. Runs the **actual** Worker `handle` over a loopback HTTP listener with a disposable, file-backed SQLite database and no external applicant data.
2. Loads the **actual** cloud UI in Chromium via Playwright at that HTTP origin.
3. Seeds two fictional legacy openings and one rejected attempt.
4. Imports five leads, confirming new openings, within-batch duplicates, an existing applied opening and an ambiguous legacy identity. Confirms pending/unranked status and no change to application history.
5. Reloads the real dashboard and verifies record display and revision.
6. Uses separate fictional browser identities; strips spoofed owner headers at the test proxy and verifies an anonymous browser is denied.
7. Simulates a response interruption **after the database accepted a commit**, recovers the original idempotent receipt, and checks no duplicate insertion.
8. Rejects stale revisions, starts a **local test timer** that sends a fictional batch, and checks the transaction receipt and actual SQLite readback.
9. Writes `qa-artifacts/discovery-local-e2e.json`, which contains **fictional assertions only**. CI uploads this limited artifact.

**Never call the local timer test an external scheduled task, nor treat synthetic authentication as proof of owner-only ChatGPT Sites access.**

## Trusted live Site acceptance — additional gate

The `live-site-acceptance` GitHub Actions job uses a separate **trusted self-hosted runner** labeled `jobsnob-qa` and an environment `jobsnob-isolated-qa`. It does not use GitHub-hosted runners or store session cookies in GitHub. Until this runner and QA Site exist, the job is pending/blocked and the final `release-acceptance-gate` must not pass.

**One-time operator prerequisites:** Provision a separate owner-only QA Site named with `qa` in the `*.chatgpt.site` hostname, with a dedicated D1 binding and an **exclusively fictional QA identity**. Configure a second independent fictional identity with no access. Never reuse the applicant's account/session or production DB. Provision the runner on a locked-down host with no access to real applicant records; profiles exist **outside** the checkout and are restricted to the QA accounts. Configure GitHub Environment protection to allow only approved owner-controlled branches and require review of code before it runs. Restrict outbound access and redact network logs; regularly rotate QA profiles.

Set the following repository environment variables (values are paths / QA metadata, **not** session contents). Keep `JOBSNOB_QA_RUNNER_READY` unset until the owner has actually provisioned and tested the trusted runner; the live job then skips and the release gate fails promptly instead of remaining indefinitely queued:

- `JOBSNOB_QA_RUNNER_READY`: `true` only after the dedicated runner, restricted QA Site and environment protection are verified.

- `JOBSNOB_QA_SITE_URL`: exact isolated QA Site HTTPS URL.
- `JOBSNOB_QA_OWNER_PROFILE_PATH`: restricted browser profile for QA Site owner, local to trusted runner.
- `JOBSNOB_QA_OUTSIDER_PROFILE_PATH`: separate signed-in fictional user, deliberately not authorized for the Site.
- `JOBSNOB_QA_SCHEDULE_BATCH_PREFIX`: stable prefix beginning `qa-` used by the authorized QA-only scheduler.

The runner must have Node 24, Playwright Chromium and required OS dependencies already available. It checks out the candidate PR commit, creates no real user tracker, and runs `node tests/discovery_live_site_acceptance.cjs`. The script refuses any non-HTTPS, non-`*.chatgpt.site`, non-QA URL. Its first read must contain only fictional QA company records and **zero application attempts**, or it stops before any write.

The live test verifies authenticated A access, outsider B denial, an actual Site/D1 import, deduplication, owner-scoped revision, readback, full dashboard reload, and a separate **externally triggered** scheduled batch whose event timestamp is after test start. Configure the external QA scheduler independently under an approved scope to produce **unique** batches with that prefix, around every five minutes. The live test only observes it; it does not create a fake scheduled event. If no independently timed import arrives within six minutes, the gate fails.

This **cannot** be completed from an ordinary chat without Sites creation and an interactive authenticated browser or a trusted runner with pre-authorized QA profiles. A one-time private QA setup is required; it need not be repeated every PR unless credentials expire.

## Release policy and mandatory status

Both `regression` and `live-site-acceptance` must succeed for `release-acceptance-gate` to pass. A skipped, queued, unavailable or failed live gate is **not** a pass. Configure GitHub branch rules to **require `release-acceptance-gate`** on `main`, prohibit bypass, and restrict publishing credentials to protected release environments. GitHub Actions code alone cannot enforce branch protection for administrators; verify the actual repository rule before claiming merges are blocked technically.

A successful live Site test still does **not** authorize changing the user's personal legacy Job Apps tracker. That requires its own approved adapter and owner-only readback before any real jobs are fed to it. Real LinkedIn/email capabilities, OS reviewer isolation, PDF byte integrity, and other release criteria remain separately applicable where relevant. Never merge, tag or publish until the full release acceptance matrix passes and the release owner authorizes it.

## Troubleshooting

- **Runner absent:** release gate remains pending; do not reroute a private authenticated test to a public CI runner.
- **QA login expired:** reject, renew only the fictional QA account in the trusted runner, rerun.
- **Nonfictional data in QA DB:** stop before writes and investigate isolation; do not erase or migrate blindly.
- **Scheduled event missing:** report schedule transport as blocked. A local timer is not a substitute.
- **Interrupted write:** check original request ID, receipt and the latest DB revision; never blindly retry with a new ID.
- **PR status green but no required branch rule:** configuration is incomplete; do not claim merge enforcement.
