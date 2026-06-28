## Reviewer 1

## Comments

Reviewer 1 - Initial submission, 08/06/2026

The paper is very well written and makes a case that results indicating that reports of increases in traffic fatalities at the start of DST are overstated, due to seasonal effects. The tests are very comprehensive.

I've provided extensive comments in the attached file, but here I list the main points/concerns:

It is unsurprising that the impact of DST changes would exhibit a decay over time. The paper is not always clear about this, in particular when it provides many results without noting the bandwidth. There must be more clarity and discussion about the bandwidth, and avoidance of comparing works of different bandwidths. As one example of this, the bandwidth should be reported in Table 9 (which is such a helpful table). This table should also report whether/how seasonality is included (e.g, some papers use monthly indices).

The limitations of the modelling are acknowledged but some are potentially quite serious - especially the limited data for the non-DST control city (Tempe), and not considering potential seasonal variation in traffic volumes around the time of DST changes. It's important (and likely not difficult) to provide traffic volume data for the cities (or potentially even states).

More importantly, the first limitation could be completely alleviated with an alternate model that may well reinforce the findings of the paper. By including seasonality and day-of-week impact (and potentially interactions of these) in the modelling. Some of the studies referred to do take seasonality into account. The research here should do the same.

There should be greater distinction between the "primary" (FARS-related) study (3 pages of the report) and the "illustrative" study. I suggest the latter be placed in an appendix. Attached file: AAAP-D-26-00952 with comments.pdf

## Reviewer 2

## Comments

Reviewer 2 - Initial submission, 10/06/2026

This paper evaluates the causal impact of Daylight Saving Time (DST) transitions on traffic safety using a geographic DiD framework with non-DST jurisdictions as counterfactuals. Moving away from traditional pre-post designs, the study reveals that previously reported spikes in total crashes are primarily artifacts of seasonal confounding. However, the analysis isolates a robust, statistically significant 26% increase localized specifically to morning (6–10am) fatal crashes following the spring-forward shift.

1. The empirical models rely strictly on absolute daily crash counts rather than true crash rates normalized against traffic volume. Because the analysis lacks high-frequency traffic data (e.g., vehicle miles traveled), it remains ambiguous whether the findings track

physical driver impairment or simple shifts in motorist density during the morning commute.

2. The primary, validated causal findings rely entirely on the Fatality Analysis Reporting System (FARS), which restricts the sample exclusively to crashes resulting in at least one death. This introduces a severity trap—the model measures an escalation in crash lethality under acute sleep deprivation rather than a universal change in baseline driver error or crash frequency.

3. The illustrative urban panel relies on a single, low-volume control city (Tempe, Arizona). This setup fails parallel trend diagnostics (F=3.29, p=0.0004) and produces false positives during arbitrary summer placebo windows, confirming that Tempe does not properly mirror the seasonal trajectories of the massive treatment cities.

4. By aggregating crashes into standard daily panels across a ±14 day window, the authors overlook a critical timeline warp. In the U.S., the clock shift at 2am means Spring-Forward Sunday is physically 23 hours long, while Fall-Back Sunday is 25 hours long. Throwing these irregular time spans directly into a daily count model introduces mechanical measurement error into the aggregate data on Day 0.