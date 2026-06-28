# Reviewer Memory — Auto Review Loop Insights

**Project**: Does Daylight Saving Time Really Increase Traffic Crashes? A National Analysis with Non-DST Controls

**Last Updated**: 2026-04-21 (Round 3)

---

## Round-by-Round Insights

### Round 1 Key Learnings
- **Critical flaw discovered**: Table N values mismatched with underlying JSON — this destroys reader trust immediately
- **AM robustness gap**: The +26% FARS AM effect needs pre-trend validation, bandwidth sensitivity, and placebo testing before claiming it's robust
- **City-level framing problem**: Claims about city-level effects (DiD with Tempe control) should be "illustrative" not "primary" when FARS national data exists
- **HARKing risk**: AM finding emerged only after total effect went null — need explicit multiplicity correction in paper
- **Mechanism inconsistency**: City data shows AM -5%, FARS shows AM +26% — needs explanation not contradiction
- **Literature comparison**: Mixing studies with different designs (panel, event study, quasi-experimental) without clear comparability matrix is misleading

**Prevention for future rounds**: Always lock table N values to JSON before any other edits. Pre-validate all robustness checks before framing effect as "robust."

---

### Round 2 Key Learnings
- **Language drift into overclaiming**: Words like "risk," "increase," "effect" are causal language; FARS AM findings should use "count effect" or "daily surge"
- **Missing critical figure**: AM event study figure was missing — daily time series by treatment status is essential for credibility
- **Placebo +14 dismissal**: The +14 day placebo showing opposite (negative) direction is actually a strength IF framed correctly as "calendar confounding," not weakness
- **Specification garden**: "Preferred specification" label is red flag — changed to "illustrative DiD" acknowledges uncertainty
- **FARS definition clarity**: "Post" window definition (how many days after DST) must be precise in main text, not appendix

**Prevention for future rounds**: Run full event study plots BEFORE writing claims about mechanisms. Flag all multiplicity explicitly. Use "count effect" consistently for FARS AM, reserve causal language for identified effects only.

---

### Round 3 Key Learnings (Final Polish)
- **Residual overclaiming**: Even after softening, phrases like "morning crash surge" still imply causality; use "morning crash concentration" instead
- **Exploratory labeling**: Fall results, bandwidth robustness, and PM findings must be explicitly marked "(exploratory)" when they're weaker or supplementary
- **Title emphasis**: Title should lead with "national analysis" and "seasonal confounding" (honest framing) not city-level evidence or hedged am findings
- **One-off instances**: Even a single instance of causal language ("crash risk per trip") in a null/exploratory context breaks the credibility of the whole paper — need full-text search before submission

**Prevention for future rounds**: Final round should be pure linting pass (language consistency, labeling, references). All substantive findings should be locked in by Round 2. Use grep/awk to find residual causal language: "risk," "increase the likelihood," "cause," "lead to" in FARS/AM contexts.

---

## Thematic Patterns Across Rounds

### 1. **Trust Through Transparency > Hidden Limitations**
- Round 1→3 progression: "FARS AM is robust" → "FARS AM is suggestive; here are the reasons for caution"
- Readers forgive honest limits; they don't forgive discovered data mismatches

### 2. **Multiplicity Must Be Explicit**
- Authors tested AM, PM, Fall, City combinations (12+ hypothesis tests)
- Bonferroni correction to p=0.026 essential, not optional
- Exploratory findings marked (exploratory) improve credibility, not harm it

### 3. **City vs. National Split**
- 7-city DiD (Tempe control) = illustrative local pattern
- FARS national (51 states) = only basis for generalization
- Paper should clearly delineate which findings rest on which data

### 4. **Mechanism Conflict Unresolved**
- City AM: -5% (null), Fall: -7.18% (sig)
- FARS AM: +26% (sig), Fall: depends on window
- **Honest framing**: "We don't understand why AM and Fall differ; geographic and outcome heterogeneity likely play a role"
- **Dishonest framing**: "These findings complement each other" (false)

---

## Red Flags to Monitor in Round 4

1. **Language drift**: Any re-introduction of "risk," "crash risk," "increase risk" in AM context
2. **Figure-text mismatch**: Main text claiming something, but figure shows null or opposite
3. **N/sample size invisibility**: Missing N values in tables or text (causes Round 1 style issues)
4. **Specification salience**: Any "preferred specification" language, or hiding sensitivity tests in appendix
5. **Mechanism overreach**: Claiming city AM patterns explain FARS AM surge without evidence

---

## Successful Interventions

- **Scripts with validation**: scripts/27_fars_am_robustness.py (bandwidth, placebo, pre-trend)
- **Figure generation from JSON**: Ensures plot values ≡ table values ≡ text claims
- **Explicit multiplicity correction**: Bonferroni p-values visible in tables, not hidden
- **Downgrading to exploratory**: Labels like "(exploratory)" and "(illustrative)" actually increase reader trust
- **Honest limitation sections**: Discussing pre-trend failures, geographic limits, and mechanistic uncertainty shows sophistication

---

## Score Trajectory & Lessons

```
Round 1: 3/10 — Data integrity + framing problems
Round 2: 6/10 — Robustness added, language tightened, but mechanism still loose
Round 3: 7/10 — Final polish on claims, exploratory labeling, title updated
Target: 7+ — THRESHOLD REACHED ✓
```

**Key insight**: Score jumped 3 points (R1→R2) when substantive fixes applied, 1 point (R2→R3) when language/labeling polished. This suggests the paper's main weaknesses are conceptual/framing, not statistical or analytical.

**For future papers**: Spend 70% effort on Round 1 fixes (data, robustness, framing), 20% on Round 2 (language consistency), 10% on Round 3 (linting). Don't plan on 4 rounds if you can kill the main problems in Round 1.

---

## Venue Recommendation Update

- **Round 1 verdict**: AAP suitable (IF 6.4)
- **Round 3 verdict**: AAP still suitable if AM framed as "acute morning concentration" not "crash surge"; national FARS data is now centerpiece
- **Backup venues**: TRIP (Transportation Research Interdisciplinary Perspectives), Journal of Safety Research
- **Not recommended**: Traffic Injury Prevention (expects stronger causal evidence)

---

## Final Checklist Before Submission (Round 4 if needed)

- [ ] All table N values match JSON
- [ ] No instances of "risk" in AM/FARS context (use "count effect" or "concentration")
- [ ] All exploratory findings labeled "(exploratory)"
- [ ] City-level findings labeled "(illustrative)"
- [ ] Figure values ≡ table values ≡ text claims
- [ ] Multiplicity correction (Bonferroni) visible in main results
- [ ] Pre-trend and placebo analysis disclosed in main or appendix
- [ ] Mechanism section honest about city-FARS AM discrepancy
- [ ] Title emphasizes "national analysis" and "seasonal confounding"
- [ ] No "preferred specification" language
