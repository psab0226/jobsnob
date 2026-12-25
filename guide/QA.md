# JobSnob verification — local/project edition

Run the [local release gate](Release_QA.md) from a clean checkout with fictional data and an isolated temporary private folder.

```sh
python -B tools/release_qa.py --browser
```

This checks initialization, source selection, duplicate prevention, application and outcome history, holds, approvals, resume evidence and review mechanics, the local SQLite tracker and backup validation, and responsive browser dashboard behavior. Use actual independent reviewer calls only when the host offers real separate execution contexts; otherwise report pending.

For optional Gmail, LinkedIn, and automated job selection, test the selected account's permitted read access independently. A simulated connector or scheduled action is not evidence of a real successful run or delivery. These integrations are optional and do not prevent manual job discovery and applications.

There is **no hosted cloud database or Sites worker to deploy or test in the local-first distribution**. Keep old QA results for previous releases as historical evidence, not promises for current features. Do not place personal user records in public CI.
