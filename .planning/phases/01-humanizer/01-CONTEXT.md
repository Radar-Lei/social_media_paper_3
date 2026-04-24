# Phase 1: 构建并运行 Humanizer 脚本 - Context

**Gathered:** 2026-04-24
**Status:** Ready for planning
**Mode:** Auto-generated (infrastructure phase — all decisions specified in PROJECT.md/REQUIREMENTS.md)

<domain>
## Phase Boundary

论文正文经 API 处理后写回 main.tex，所有 LaTeX 结构完好无损。

</domain>

<decisions>
## Implementation Decisions

### Claude's Discretion
All implementation choices are at Claude's discretion — pure infrastructure phase. Requirements are fully specified in REQUIREMENTS.md (PARSE-01 through API-06, OUT-01/OUT-02). Key parameters already decided:
- API: BunnyScholar Humanizer, isUltra=true, language=en
- Chunking: ≤500 chars by complete sentences
- personalTerms: cover all domain terms + placeholders
- Rate limiting: 2s delay, 429 retry, 402 graceful stop
- Output: direct overwrite of main.tex

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `paper/main.tex` — target LaTeX file (~770 lines, Elsevier cas-dc template)
- Python 3.14 virtual environment at `.venv`
- `requests` library available for HTTP calls

### Established Patterns
- Scripts in `scripts/` directory with numeric prefixes
- Python with pathlib for file paths
- f-string formatting for output

### Integration Points
- `paper/main.tex` — input and output file
- BunnyScholar API endpoint: `POST https://bunnyscholar.cn/api/open/humanizer`

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase. Refer to ROADMAP phase description and success criteria.

</specifics>

<deferred>
## Deferred Ideas

None — infrastructure phase.

</deferred>
