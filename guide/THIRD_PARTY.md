# Shortlist credits

## Code adapted from AI Job Search

[Mads Lorentzen and ai-job-search contributors](https://github.com/ai-job-search-dev/ai-job-search/blob/71c9b983e764193a9d494c739325c929eae90629/tools/rank_state.py) wrote the two functions in [shortlist_math.py](../tools/shortlist_math.py). We use their Unicode-aware norm function to flag possible duplicate titles for inspection, never to discard them. We adapted overall_score to accept JobSnob’s percentage weights at runtime and round decimal totals consistently. The short commands and separate first-pass ranking also draw on [their ranking workflow](https://github.com/ai-job-search-dev/ai-job-search/blob/71c9b983e764193a9d494c739325c929eae90629/.claude/commands/rank.md).

## Design references

- [Career Ops by Santiago Fernández de Valderrama](https://github.com/career-ops-hq/career-ops/blob/ea1dfb3baf34bcd3f893af72a7031aea87683598/batch-evaluate-gemini.mjs) separates quick matching from full evaluation. Our first pass runs locally with no model calls.
- [Job Agent by the job-agent authors](https://github.com/kevin-2023-code/job-agent/blob/58e5274e78c5fab9d5a67522a38897a30c31ecff/docs/scoring.md) separates confidence from score and highlights blocking conditions. JobSnob uses its own evidence and uncertainty rules.

We used the ideas from these two projects without copying their code or prompts. No external services or endorsements are implied.

## AI Job Search license

MIT License

Copyright (c) 2026 Mads Lorentzen and ai-job-search contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
