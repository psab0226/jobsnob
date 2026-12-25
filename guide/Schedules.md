# Optional job discovery and outcome schedules

JobSnob is useful without any scheduled task. **Reuse the user's existing authorized sourcing** before creating another task. Manual postings, selected employer boards, LinkedIn alerts, job recommendations and existing agent feeds are all possible inputs; no particular provider is mandatory.

## Sources and setup

1. Ask whether there are existing job-search tasks, job alerts, saved postings, CSV/JSON feeds or manual shortlists. Confirm scopes, permissions, geography, sources and the last actual successful run.
2. If no source exists, offer manual employer searches, provider alerts or a periodic scan. User chooses whether to enable it. Suggest source search terms and let the user configure external account settings themselves.
3. LinkedIn sourcing requires opt-in and permitted access. Treat alerts, recommendations and Saved separately; distinguish inaccessible entries from zero jobs. Never change LinkedIn settings or Saved state without permission.
4. Scheduled sourcing and optional Gmail outcome tracking are **separate** choices. Email needs approved mailbox access, scoped reads and exact attempt matching; do not move, delete, mark read or send mail.
5. Every run must report what was actually searched, when it ran, which sources were blocked, what was found and whether results were saved. A configured schedule is not proof of dispatch or delivery.

## Saving and duplicate prevention

The user's selected local tracker is authoritative only when the task has verified access to its actual private folder. A scheduled assistant that cannot access that folder must report the leads in chat and provide a private dated progress JSON, **not pretend they were saved**. Another conversation's tool permissions do not transfer automatically. A record in a public repository is never an application or saved tracker record.

Match by employer and requisition first, then canonical source URL. Treat ambiguous roles as review candidates and retain previous applications and user Pass decisions. Run complete JD screening and independent reviews only when the prerequisites and tools exist; otherwise keep provisional work pending.

## Notification and outcome safeguards

Use permitted dashboard/in-chat notices; external messages require separate approval. Keep existing application outcomes and user-declined roles distinct. A rejection email never blacklists all roles at an employer. A user Pass may contribute to a proposed screening improvement but cannot silently change weights or constraints.

Host scheduling can fail or lack the same browser/session access as interactive chat. If the last timed run or delivery cannot be verified, mark automatic intake unverified and offer manual/on-demand intake. Do not create overlapping tasks or resume previously paused tasks without permission.
