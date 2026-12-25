# JobSnob — Discovery-to-dashboard improvement (release candidate draft)

**Release status: not published.** These notes describe proposed user-facing behavior. The update requires deployment to each user's chosen private tracker and completed release acceptance before it becomes available.

## What's improved

- **Add discovered jobs to your existing private dashboard.** Review a discovery batch and save it directly to the same tracker, rather than copying an entire dashboard snapshot.
- **Avoid repeated opportunities.** JobSnob identifies matching requisitions and links, and flags uncertain matches for review instead of creating another application entry.
- **Preserve your history.** Importing opportunities never changes previous applications, rejections, holds or existing résumé files.
- **Know what's actually saved.** Each import reports whether records were added, already present, or need review; it confirms database storage with a readback.
- **Safer retries.** Interrupted saves can recover an earlier transaction without duplicating jobs.
- **New opportunities start as pending.** They are ranked only after the necessary eligibility checks and independent assessment.

## Availability and limitations

- **A verified private tracker connection is required.** A job shown in ChatGPT or Claude is not automatically saved when the assistant cannot reach your authenticated tracker. In that case, JobSnob explicitly reports it as not saved and offers a reviewable import.
- **Unattended scheduled intake requires a tested scheduler.** Scheduled delivery is enabled only after the selected host actually runs, imports and reads back a job batch.
- **Older Job Apps trackers require a compatible adapter.** This update does not silently migrate or replace an existing database.

## Upgrade

Your existing tracker and application history must remain unchanged until you approve an upgrade. Back up the private tracker, deploy the verified new cloud version to the same owner-only Site, and confirm the new revision and existing records before enabling any new import workflow. Do not configure additional sync services or a second tracker.

[Private cloud guide](guide/Cloud_Deployment.md) · [Discovery delivery](guide/Discovery_Tracker_Delivery.md) · [Automated QA and prerequisites](guide/Automated_Discovery_QA.md)
