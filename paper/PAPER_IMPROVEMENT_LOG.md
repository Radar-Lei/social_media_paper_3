# Paper Improvement Log

## Score Progression

| Round | Score | Verdict | Key Changes |
|-------|-------|---------|-------------|
| Round 0 (original) | 6.5/10 | Almost | Baseline: good content but structural issues, missing FARS table, overfull hbox |
| Round 1 | 7/10 | Almost | Added FARS table, shortened title, added CIs, clarified illustrative framing |
| Round 2 | 7.5/10 | Yes (minor revisions) | Streamlined Discussion, added MDE analysis, fixed overfull, cleaned bib |

## Round 1 Review & Fixes

### Review Summary (Claude Opus 4.6, fresh context)
- **Score**: 6.5/10
- **Verdict**: Weak Accept
- **Key Weaknesses**: (1) CRITICAL: Paper structure unclear — city-level vs FARS hierarchy; title too long. (2) MAJOR: Missing FARS results table; no CIs; exploratory fall results need clearer labeling. (3) MINOR: Long roadmap paragraph; overfull hbox warnings.

### Fixes Implemented
1. Shortened title from 26 words to 13 words
2. Added FARS results summary table (Table 5) with CIs and pre-trend tests
3. Shortened Introduction roadmap paragraph
4. Added 95% confidence intervals to key FARS results in text
5. Added illustrative framing reinforcement for city-level analysis
6. Added explicit non-confirmatory statement for exploratory fall results

## Round 2 Review & Fixes

### Review Summary (Claude Opus 4.6, fresh context)
- **Score**: 7/10
- **Verdict**: Accept with minor revisions
- **Key Weaknesses**: (1) MAJOR: Discussion section redundant (seasonal confounding explained twice). (2) MAJOR: Missing MDE analysis for null result paper. (3) MAJOR: AM bandwidth table overfull 111pt. (4) MINOR: Abstract wording, informal equation, unused bib entries.

### Fixes Implemented
1. Deleted "Why Seasonal Confounding Matters" subsection (redundant with Robustness section)
2. Added concrete MDE analysis to Limitation #3 (±5.6 crashes/day, ±4%)
3. Fixed FARS table overfull by restructuring resizebox placement
4. Changed abstract "assembles" to "uses"
5. Replaced informal Eq.4 with inline text description
6. Cleaned 27 unused bib entries

## PDFs
- `main_round0_original.pdf` — Before improvement loop
- `main_round1.pdf` — After Round 1 fixes
- `main_round2.pdf` — Final version after Round 2 fixes

## Final State
- Pages: 17
- Overfull hbox: 1 (cas-dc template title artifact only)
- Undefined references: 0
- Duplicate labels: 0
- Unused bib entries: 0 (cleaned)
