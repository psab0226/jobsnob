# JobSnob 1.0.2 — presentation QA

Scope: responsive HTML overview, navigation, historical links and version labels. The [1.0.0 workflow acceptance](QA_1.0.0.md) and [1.0.1 presentation QA](QA_1.0.1.md) remain the reference for unchanged functionality.

| Check | Result |
| --- | --- |
| Live public HTML | Opened the exact candidate commit via HTMLPreview. All three content sections rendered, embedded image loaded, headline rendered on one line at 1363 CSS pixels, no forced line breaks or horizontal page overflow. |
| Navigation | All eight rendered links checked; the start CTA successfully scrolled to its target. README, starter, cloud and user-guide URLs point to the intended repository paths. |
| Responsive structure | Viewport declaration and responsive CSS checked; the opportunity map has a narrow-screen role-card alternative, grids stack and text wraps naturally. |
| Static documentation | 39 Markdown documents, 160 links, 23 tables and 16 code blocks checked; no errors. |
| HTML integrity | One H1, emphasized “right”, embedded image matches source, no forced line breaks or scripts, valid internal anchor and intended link destinations. |
| Archive integrity | Candidate Git tree verified: HTML present, current overview PDF absent. Historical PDFs remain in earlier tags. |
| Dashboard regression | All three dashboard regression groups passed. |
| Cloud regression | Tests and build passed using a disposable manifest. No live cloud instance or user data modified. |

## Verification boundary

Live desktop layout was inspected through rendered DOM and computed dimensions. Browser screenshot capture timed out, and local Chromium was unavailable; full screenshot-based desktop and handset visual inspection was not completed. Mobile checks are static, not a substitute for an actual phone-width rendering test. Recommended manual follow-up: check 320, 390, 768 and 1440 CSS pixels for wrapping, chart/card substitution and navigation.

The online preview depends on the third-party HTMLPreview service. The HTML is self-contained and can also be downloaded directly from GitHub and opened locally. Do not enter private job-search data into public previews. No database migration, dashboard behavior change or change to résumé PDF generation is required.
