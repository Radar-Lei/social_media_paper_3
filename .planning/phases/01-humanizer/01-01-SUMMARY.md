---
phase: 01-humanizer
plan: 01
subsystem: text-processing
tags: [bunnyscholar, humanizer-api, latex-parser, ai-detection, placeholder-system]

# Dependency graph
requires:
  - phase: none
    provides: first phase
provides:
  - "scripts/29_humanizer.py -- complete humanizer pipeline"
  - "paper/main.tex -- body text processed by BunnyScholar API"
  - "paper/main.tex.bak -- backup of original"
affects: [02-compile, 03-skill]

# Tech tracking
tech-stack:
  added: [requests, bunnyscholar-api]
  patterns: [number-only-bracket-placeholders, sentence-chunking, state-machine-latex-parser]

key-files:
  created:
    - scripts/29_humanizer.py
  modified:
    - paper/main.tex

key-decisions:
  - "Number-only bracket placeholders [101], [202] instead of XPHX_ prefix tokens -- API preserves numbers reliably without case changes"
  - "X-API-Key header authentication instead of apiKey in payload body"
  - "Clause-level splitting for sentences exceeding 500 chars (semicolons, then conjunctions, then commas)"

patterns-established:
  - "Placeholder numbering: citations=100+, math=200+, refs=300+, labels=400+, cmd=500+"
  - "Multi-pass placeholder restoration: CMD [5xx] first, then all others, then safety pass"
  - "Environment skip stack: state machine tracks nested LaTeX environments to preserve verbatim"

requirements-completed: [PARSE-01, PARSE-02, PARSE-03, PARSE-04, PARSE-05, PARSE-06, API-01, API-02, API-03, API-04, API-05, API-06, OUT-01, OUT-02]

# Metrics
duration: ~45min
completed: 2026-04-24
---

# Phase 1 Plan 01: Build and Run Humanizer Script Summary

**LaTeX body text processed via BunnyScholar Humanizer API with number-only bracket placeholder system, 0 leftover placeholders, 771-line output preserved**

## Performance

- **Duration:** ~45 min (Task 1 automated, Task 2 manual API run)
- **Started:** 2026-04-24T04:32:00Z
- **Completed:** 2026-04-24T05:20:00Z
- **Tasks:** 2
- **Files modified:** 2 (scripts/29_humanizer.py, paper/main.tex)

## Accomplishments
- Built complete humanizer script (668 lines) with LaTeX parser, placeholder system, sentence chunker, and API integration
- Processed all prose segments in main.tex through BunnyScholar Humanizer API (isUltra=true)
- All LaTeX commands preserved: citations, inline math, cross-references, environments, structural commands
- 0 leftover placeholders in output, 771 lines maintained, backup saved at main.tex.bak

## Task Commits

Each task was committed atomically:

1. **Task 1: Build humanizer script** - `a102fae` (feat) + `12a13cd` (fix: switch to number-only bracket placeholders)
2. **Task 2: Run humanizer against real API** - completed manually by user (no separate commit; main.tex overwritten in-place)

## Files Created/Modified
- `scripts/29_humanizer.py` - Complete humanizer pipeline: parse LaTeX, protect commands with [NNN] placeholders, chunk by sentences, call BunnyScholar API, restore placeholders, write back
- `paper/main.tex` - Body text (maketitle to CRediT section) processed by API; all environments/tables/figures/equations untouched
- `paper/main.tex.bak` - Backup of original pre-processing main.tex

## Decisions Made
- **Number-only bracket placeholders:** Switched from XPHX_ prefix tokens to [101], [202] format because the API was modifying letter-based placeholders (case changes, word insertion). Numbers in brackets are preserved reliably.
- **X-API-Key header auth:** API requires key in HTTP header rather than request body, discovered during Task 2 execution.
- **Clause-level sentence splitting:** For sentences exceeding 500 chars, split at semicolons first, then comma+conjunction boundaries, then any comma. Avoids mid-word breaks.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Placeholder system redesigned from XPHX_ tokens to number-only brackets**
- **Found during:** Task 1 verification / Task 2 execution
- **Issue:** Original XPHX_ prefix placeholders (e.g., XPHX_CITE_001) were being modified by the API -- case changes, word insertions between parts of the token
- **Fix:** Switched to number-only bracket format [101], [202], [301] etc. with category-based numbering ranges. API preserves these reliably.
- **Files modified:** scripts/29_humanizer.py
- **Verification:** All placeholders restored successfully after API processing (0 remaining)
- **Committed in:** 12a13cd

**2. [Rule 1 - Bug] API authentication method corrected**
- **Found during:** Task 2 execution
- **Issue:** Plan specified apiKey in JSON payload body, but API requires X-API-Key header
- **Fix:** Added headers dict with X-API-Key and Content-Type
- **Files modified:** scripts/29_humanizer.py
- **Verification:** API returns 200 with processed text

---

**Total deviations:** 2 auto-fixed (2 bugs)
**Impact on plan:** Both fixes were necessary for correct API interaction. No scope creep.

## Issues Encountered
- Initial XPHX_ placeholder approach failed because the API treated letter-based tokens as natural text and modified them. Resolved by switching to number-only bracket format which the API preserves.

## User Setup Required
None - API key is already configured in the script. No external service configuration needed.

## Next Phase Readiness
- main.tex is ready for LaTeX compilation (Phase 2)
- Backup available at main.tex.bak for comparison
- All LaTeX structural elements preserved; compilation should succeed without errors
- Script is ready to be extracted into a reusable skill (Phase 3)

---
## Self-Check: PASSED

- [x] scripts/29_humanizer.py exists
- [x] paper/main.tex exists (771 lines)
- [x] paper/main.tex.bak exists (backup)
- [x] 01-01-SUMMARY.md created
- [x] Commit a102fae found (feat: build humanizer script)
- [x] Commit 12a13cd found (fix: number-only placeholder system)

---
*Phase: 01-humanizer*
*Completed: 2026-04-24*
