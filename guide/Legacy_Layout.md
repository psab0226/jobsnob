# Optional legacy layout only

Use this format only when explicitly selected with both required contact links. Use tools/Resume_Layout.py and its docstring for the exact JSON format. Run --measure and use --generate and --verify with the reviewed digest and size.

## Approved one-page resume layout

- Fix a single US Letter page at 612 × 792 pt. Leave **36 pt of visible white space at both top and bottom**. This is the target and minimum on each end. Measure from the paper edges to the first and last visible marks, including descenders. The available height is 720 pt. Keep 34 pt side margins. Never resize the page, clip Education, shrink the margins or push content to a second page.
- Use black Liberation Sans. Center the 14 pt bold legal name and the 10.5 pt contact line with vertical bars between location, linked email, phone and underlined LinkedIn. Use SUMMARY, SKILLS, WORK EXPERIENCE, EDUCATION in order. Use uppercase 11.25 pt bold headings with a 0.6 pt rule 3.6 pt below the baseline. Bold skill labels, employers, schools and topic headings. Italicize roles and right-aligned dates. Keep locations regular.
- Start section and employer rows at x = 34 pt, dates flush to x = 578 pt, topics and bullet markers at x = 39 pt and bullet text at x = 51 pt on every line. Summary width is 544 pt and bullet text width is 527 pt. Keep at least 6 pt between a role or education entry and its dates.
- **Fit by rendered height.** During customization, measure the actual words in the chosen font, size and available width. Sum the wrapped lines at their line spacing, all fixed rows, heading and paragraph gaps, and visible text above and below the outer baselines. Use line counts by paragraph and employer to locate edits. Character count and pixel density are descriptive only. There is no universal line or character target.
- Start at 10.5 pt body text. Prefer 10.5 or 10 pt for readability. Test 9.5 or 9 pt only when warranted and visually comfortable. Use one body size throughout, never below 9 pt. Start with 12.75 pt line spacing scaled by body size divided by 10.5. At 10.5 pt use 16.5 pt from name to contacts, 20 pt before a section, 16.6 pt to its first row, 13.35 pt between skills or education rows, 18.75 pt before later employers, 15.25 pt to the first topic, 16.55 pt before later topics and 14.6 pt before each bullet. Adjust internal spacing consistently to fill the fixed area. Never stretch a single gap to force a fit.
- **Natural wrapping.** Treat each summary and each bullet as a single paragraph. Normalize imported whitespace within it. Add words in order while the next space and whole word fit. Never move words to lengthen a short final line. If a product name splits or a short ending looks awkward, propose tighter wording at customization and measure again. Preserve the wording after approval.
- If the page overflows, looks crowded or requires awkward spacing, report the excess height and approximate lines to recover. Return to customization, tighten the least useful wording and remove redundant evidence before reducing readability. If sparse, check the font size, spacing and any omitted relevant evidence. Reapprove substantive changes. Reject any draft that still fails.

### Required PDF checks


Run tools/test_pdf.py and tools/Resume_Layout.py --verify with the reviewed version and --local-gate JOB_ID RUN_ID (or --gate PRIVATE_RUN.json --feedback PRIVATE_FEEDBACK.json). The original applicant’s personal calibration files remain private. Use the synthetic test instead.
1. Reopen each actual PDF. Require one Letter page and equal 36 pt visible top and bottom margins in a 288 dpi proof. Check the last degree, side limits, date clearance, rule alignment, hanging indents, readable type, role separation and no overlap or clipping.
2. For every nonfinal line in the summary and each bullet, measure that line plus a space and the first word on the next line using the actual font and size. Reject if it fits. Use synthetic test cases to check wrapping. Allow genuine wraps and short final lines. Do not join separate paragraphs.
3. Compare selectable text, sequence, bullet counts, names, dates and both link destinations to approved content. Check the rendered page at normal size. A technical pass still requires a readability and employer-balance review. Check both filenames and PDF metadata under the application naming rules.

