# JobSnob verification

Use the unified [release gate](Release_QA.md) for every candidate: `python -B tools/release_qa.py`.

Run these checks from the project root in a fresh, disposable copy. Set JOBSNOB_HOME to a new, empty, owner-only temporary directory outside Git for the entire test session. Verify the path with `python tools/jobsnob_home.py` before setup creates a local tracker. Keep fictional inputs out of your own working folder.

```sh
python -B setup.py --host both
python -B tools/test_storage.py
python -B tools/shortlist.py --demo > demo.html
```

## What to check

- Setup checks both sets of local definitions, application records, approvals, holds, intake, notifications, scoring, shortlist behavior and PDF layouts. It also tests story reuse, private context, fitting evidence and optional LinkedIn actions using fictional records.
- Storage tests cover transfers, conflicts, integrity and permissions. Follow the [upgrade guide](Upgrade.md) separately when moving an existing installation.
- The [100-posting example](Shortlist.md) should show five picks, 55 alternatives, ten incomplete postings, 20 outside limits and ten repeats. Six alternatives tie the fifth pick. The test also checks that the preview preserves the tracker, conflicting copies stay out of the picks and imported jobs await review. Run `python -B tools/test_shortlist.py` to repeat this check on its own.

## What still needs a live check

Verify assistant skills, independent reviewers, browser access, PDF layout for your own résumé, scheduled tasks and any optional sync service in your environment. Synthetic examples cannot measure how well the ranking predicts your preferences or interview outcomes.


## 1.0.0 cloud release gate
Run `cd cloud && npm test` and the standalone dashboard tests. A passing SQLite/D1 mock test does not establish live deployment or host compatibility. Verify private Site sign-in, clean onboarding and actual commit/readback, persistent status changes, notification actions and a fresh-chat handoff in each of ChatGPT and Claude. Record failures and exact limitations before merging to main.
[1.0.0 acceptance results](QA_1.0.0.md).
