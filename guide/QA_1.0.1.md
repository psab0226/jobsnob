# JobSnob 1.0.1 — documentation and presentation QA

Scope: documentation, release presentation and narrow-screen CSS containment. No database migration, tracker schema, scoring, notification logic or assistant workflow change. The [1.0.0 end-to-end acceptance](QA_1.0.0.md) remains the baseline for host and cloud workflow verification.

## Checks

| Check | Result |
| --- | --- |
| Two-page overview | Both A4 pages rasterized and visually inspected. Live GitHub PDF viewer opened the new file. |
| Live GitHub Markdown | README and all 59 other Markdown files (including agent/skill definitions), checked for rendered content, images and desktop container overflow on dev. No missing images or overflowing Markdown containers observed. |
| Readability | README opportunity map includes detailed alt text and a text explanation so it remains understandable at small widths without relying on the image. |
| Static Markdown | User-facing guides parsed as GFM, with repository-relative links, anchors, headings, table cells and code fences checked. |
| Standalone HTML | Both interactive pages opened from the public dev source in a browser preview; all seven blank setup steps and the fictional dashboard demo with job details were exercised. Neither was given personal data. |
| Responsive containment | README tested in GitHub's adjustable content pane (929 and 845 CSS-pixel document widths). CSS reviewed for both standalone pages; addressed grid/table containment, control widths, wrapping and cloud patch preview wrapping. |
| Browser dashboard test | Passed dependency-free submission, status, eligibility, duplicate, sort and notification regression tests. |
| Cloud test and build | Passed owner isolation, authorization, origin, persistence, conflict, idempotency, notifications and history tests. Build succeeded with a disposable instance manifest. No real cloud deployment was modified. |

## Known verification boundary

The live browser supports a fixed 1363 CSS-pixel viewport; a device-width viewport and mobile emulator were unavailable. Narrow-pane rendering and CSS inspection are not equivalent to live mobile visual QA. Full phone/tablet screenshots remain an open follow-up. For manual verification use 320, 390, 768 and 1440 CSS-pixel widths; check dashboard horizontal table scrolling, wrapping of long job names and patches, the onboarding step navigation, and the GitHub README's text and graph. Do not enter private data into third-party preview services; download the HTML files and open them locally.

The release is a compatible patch; all prior release tags and acceptance evidence remain intact.
