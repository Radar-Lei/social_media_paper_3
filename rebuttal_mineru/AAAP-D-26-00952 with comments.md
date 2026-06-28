# Accident Analysis and Prevention

# Does Daylight Saving Time Increase Traffic Crashes? Seasonal Confounding and a Morning Fatality Effect --Manuscript Draft--

<table><tr><td>Manuscript Number:</td><td>AAAP-D-26-00952</td></tr><tr><td>Article Type:</td><td>Full Length Article</td></tr><tr><td>Keywords:</td><td>daylight saving time, traffic crashes, difference-in-differences, control group, seasonal confounding, null result</td></tr><tr><td>Abstract:</td><td>Whether Daylight Saving Time (DST) transitions increase traffic crashes remains a contested policy question, with prior studies reporting 5--7% increases after spring-forward but lacking a non-DST control group to isolate the clock-shift effect from seasonal confounding.We address this gap using a difference-in-differences (DiD) design with jurisdictions that do not observe DST as controls.An illustrative city-level analysis uses police-reported crash data from seven U.S. cities (2012--2025), including Tempe, Arizona---which does not observe DST---as a control.Our primary analysis uses the Fatality Analysis Reporting System (FARS), covering 375,658 fatal crashes across all 51 U.S.\ states from 2012 to 2022, with Arizona and Hawaii as non-DST controls.In both analyses, the widely reported spring-forward increase in total crashes disappears once a non-DST control group is included; the FARS-based DiD, which satisfies pre-trend tests, confirms a precise null for overall fatal crashes.However, morning (6--10 AM) fatal crashes increase significantly after spring-forward, consistent with the sleep-deprivation mechanism and robust across bandwidths and control-state exclusions.The fall-back effect on total crashes likewise vanishes with controls, indicating that previously reported autumn effects are attributable to seasonal confounding rather than the clock shift itself.These findings suggest that prior research has overestimated DST&#x27;s overall crash effect, while underscoring a targeted morning-risk increase that merits policy attention.</td></tr></table>

## Highlights

Does Daylight Saving Time Increase Traffic Crashes? Seasonal Confounding and a Morning Fatality Effect

Anonymous Author(s)

\- Spring-forward crash effect disappears with a non-DST control city (Tempe, AZ)

\- FARS national analysis (375,658 fatal crashes) with non-DST controls confirms null

\- Morning (6–10 AM) fatal crashes rise significantly after spring-forward (+26%)

\- Fall-back crash effects vanish with controls, indicating seasonal confounding

\- Prior total DST crash effect estimates likely overstate the true impact

# Does Daylight Saving Time Increase Traffic Crashes? Seasonal Confounding and a Morning Fatality Effect

Anonymous Author(s) $^{4}$

$^{a}$ [Blinded for review],

## ARTICLE INFO

Keywords:
daylight saving time
traffic crashes
difference-in-differences
control group
seasonal confounding
null result

## ABSTRACT

Whether Daylight Saving Time (DST) transitions increase traffic crashes remains a contested policy question, with prior studies reporting 5–7% increases after spring-forward but lacking a non-DST control group to isolate the clock-shift effect from seasonal confounding. We address this gap using a difference-in-differences (DiD) design with jurisdictions that do not observe DST as controls. An illustrative city-level analysis uses police-reported crash data from seven U.S. cities (2012–2025), including Tempe, Arizona—which does not observe DST—as a control. Our primary analysis uses the Fatality Analysis Reporting System (FARS), covering 375,658 fatal crashes across all 51 U.S. states from 2012 to 2022, with Arizona and Hawaii as non-DST controls. In both analyses, the widely reported spring-forward increase in total crashes disappears once a non-DST control group is included; the FARS-based DiD, which satisfies pre-trend tests, confirms a precise null for overall fatal crashes. However, morning (6–10 AM) fatal crashes increase significantly after spring-forward, consistent with the sleep-deprivation mechanism and robust across bandwidths and control-state exclusions. The fall-back effect on total crashes likewise vanishes with controls, indicating that previously reported autumn effects are attributable to seasonal confounding rather than the clock shift itself. These findings suggest that prior research has overestimated DST’s overall crash effect, while underscoring a targeted morning-risk increase that merits policy attention.

## 1. Introduction

Road traffic crashes remain a leading cause of preventable death worldwide, claiming approximately 1.35 million lives annually (World Health Organization, 2018). In the United States alone, over 40,000 fatalities and millions of injuries occur each year on roadways (National Highway Traffic Safety Administration, 2022). Identifying modifiable risk factors is essential for evidence-based safety policy. Daylight Saving Time (DST) transitions—which affect over 1.5 billion people worldwide, generating an abrupt one-hour shift in sleep timing twice each year—have attracted substantial attention as one such factor. A growing body of research documents adverse consequences of the spring-forward transition, including increased myocardial infarction rates (Janszky and Ljung, 2008), workplace injuries (Barnes and Wagner, 2009), and traffic crashes (Smith, 2016; Coren, 1996; Fritz, VoPham, Wright and Vetter, 2020). In the traffic safety domain specifically, Smith (2016) estimated a 5–7% increase in fatal motor vehicle crashes following the spring transition, and Fritz et al. (2020) reported a pooled odds ratio of 1.06 in a meta-analysis of road traffic incidents.

These findings have had real policy consequences. The European Commission cited health and safety evidence—including traffic crash research—in its 2018 proposal to abolish seasonal clock changes across the European Union (European Commission, 2018). In the United States, the Sunshine Protection Act, which would make DST permanent, has been introduced in multiple sessions of Congress, with proponents citing crash reduction as a key benefit. The American Academy of Sleep Medicine has called for the elimination of DST transitions, again referencing traffic safety evidence (Rishi, Ahmed, Barratt, Dahiya, Durmer, Kapur, Kotagal, Kunisaki, Kushida, Maganti, Maski, Ramar, Redline, Rowley, Shelgikar and Trotti, 2020). The policy stakes are substantial: any legislation affecting clock time for hundreds of millions of people should rest on credible causal evidence.

Yet a critical methodological limitation pervades nearly all existing DST–crash studies: the absence of an untreated control group. Because DST transitions affect all jurisdictions simultaneously within a time zone, the standard research design compares crash outcomes before and after the transition within the same set of locations—a pre–post design that is vulnerable to seasonal confounding. March, when the spring-forward transition occurs, is a period of rapid change in weather, daylight duration, and driving patterns as winter gives way to spring. Without a control group that experiences these same seasonal changes but does not undergo the clock shift, it is impossible to distinguish a genuine DST effect from the normal seasonal trajectory of crash counts.

This paper provides, to our knowledge, the first multi-city difference-in-differences (DiD) study of DST and police-reported traffic crashes that includes a non-DST control group. We assemble crash data from seven U.S. cities spanning 2012–2025: six cities that observe DST (New York City, Chicago, Los Angeles, Seattle, Boston, and Denver) and one city that does not (Tempe, Arizona). Arizona has been exempt from DST since 1968 under the Uniform Time Act, observing Mountain Standard Time year-round (Arizona State Legislature, 1968). Tempe therefore experiences the same seasonal patterns in weather and daylight as the treatment cities but does not undergo the clock shift, providing a natural counterfactual for what crash trends would look like absent the DST transition.

Our key finding is striking: the widely reported DST crash effect disappears when a proper control group is included. In a specification that replicates the standard approach—three cities (NYC, Chicago, LA) with no control group—we recover the familiar result: +7.8 crashes per day (+2.9%, p = 0.002). However, when we estimate a DiD model with Tempe as the control, the spring-forward effect is -0.30 crashes per day (-0.2%, p = 0.916)—a precise null. This null is robust across every alternative specification we consider: log-transformed outcomes (p = 0.807), crash rates per capita (p = 0.823), percentage deviations from city-event means (p = 0.568), weather controls (p = 0.856), all tested bandwidths, every leave-one-out city exclusion, and randomization inference (p = 0.868).

Our primary analysis uses the Fatality Analysis Reporting System (FARS), which covers 375,658 fatal crashes across all 51 states from 2012–2022, with Arizona and Hawaii serving as non-DST controls. The FARS analysis confirms the total-crash null $p = 0.954$ and—critically—passes the pre-trend test for total crashes $F = 0.73, p = 0.725$ , unlike the city-level analysis. The FARS data also reveal an important nuance: morning (6–10 AM) fatal crashes increase by 26% $p = 0.007$ after the spring-forward transition, even with the non-DST control group, though we note that the total-crash pre-trend test does not directly validate the AM-specific finding. This morning effect is consistent with the sleep-deprivation mechanism emphasized in prior literature (Coren, 1996; Barnes and Wagner, 2009) and suggests that elevated fatal crash frequency is concentrated in the hours when circadian misalignment is most severe. Notably, the city-level AM result goes in the opposite direction (-5.0%, p = 0.059), a conflict we discuss in detail in Section 8.

These results paint a more nuanced picture than either the prior literature or a simple null finding would suggest. Total DST crash effects are likely artifacts of seasonal confounding, but the robust increase in morning fatal crash counts from spring-forward sleep loss is statistically robust and potentially policy-relevant.

This paper makes three primary contributions to the literature. First, we introduce a non-DST control group into the DST-crash analysis, addressing the fundamental identification challenge that has limited prior work. Second, we demonstrate that the widely cited total-crash effect (5–7%) disappears with proper controls, revealing seasonal confounding as a key driver of prior findings. Third, using national fatal crash data with validated parallel trends, we identify a robust increase in morning fatal crash counts following the spring-forward transition—a finding that survives multiple robustness checks and multiplicity correction.

The remainder of this paper is organized as follows. Section 2 reviews the literature. Sections 3 and 4 describe our data and methods. Sections 5 and 6 present city-level results. Section 7 reports the primary FARS analysis. Section 8 discusses implications. Fig. 1 summarizes the research framework.

## 2. Literature Review

## 2.1. DST and Traffic Safety

The relationship between DST transitions and traffic safety has been studied for over four decades. The earliest quantitative evidence comes from Hicks, Lindseth and Hawkins (1983), who documented increased traffic accidents following DST changes using U.S. data from the late 1970s. Coren (1996) provided more rigorous evidence using Canadian data, finding a significant increase in traffic accidents on the Monday following the spring-forward transition and attributing the effect to acute sleep deprivation. Varughese and Allen (2001) confirmed this pattern in U.S. data, reporting a modest but significant increase in fatal crashes during the week after spring-forward.

The most widely cited causal estimate comes from Smith (2016), who exploited the 2007 extension of DST dates under the Energy Policy Act as a natural experiment. Using data from the Fatality Analysis Reporting System (FARS) for 2002–2011, Smith estimated approximately 30 additional fatal crashes nationally in the week following the spring transition, representing a 5–7% increase. This study leveraged the fact that the policy change created “treated” weeks (newly under DST) and “control” weeks (always under DST or never under DST), enabling a more credible identification strategy than simple before–after comparisons. However, this design exploits a one-time policy change rather than geographic variation in DST adoption, and the control weeks are drawn from different months, introducing potential seasonal confounding of a different kind.

Subsequent work has extended the geographic scope. Lahti, Sysi-Aho, Haukka and Partonen (2010) found elevated accident risk following the spring transition in Finland. Prats-Uribe, Tobias and Prieto-Alhambra (2018) documented excess fatal road traffic accident risk on the day of DST change in Spain. Robb and Barnes (2018) analyzed 12.6 million accident claims in New Zealand and found a 16% increase on the first day after the spring transition. Molina, Al-Deek and Ishak (2022) examined Florida crash data and found significant increases in the days following spring-forward. Laliotis and Sakellariou (2023) studied European data and estimated that permanent standard time could prevent approximately 30 fatal crashes per year across the continent. Sherlock, Sherlock and Carey (2022) applied a regression discontinuity design to Great Britain's road traffic casualty data, finding a statistically significant increase after the spring clock change. Woods, Farmer and Tefft (2025) disentangled the effects of sleep disruption from changing light conditions, finding that both channels contribute. Fritz et al. (2020) provided a meta-analysis confirming that the spring transition is associated with a small but statistically significant increase in road traffic incidents (pooled OR = 1.06, 95% CI: 1.01–1.10).

Several studies have reported null or mixed results, though these are less prominent in the literature. Carey and Sarma (2017) conducted a systematic review of 24 studies and found substantial heterogeneity, with inconsistent results driven by differences in crash severity, geographic context, and methodology. Coate and Markowitz (2004) found that longer evening daylight under DST reduced pedestrian fatalities but had no significant effect on vehicle occupant fatalities. The publication bias toward positive findings in this literature has not been formally assessed but is a concern given the strong prior belief that DST “must” affect crash risk through sleep deprivation.

![](images/7cc1aa69017ebe5ba469d031bf33768334898b1033d692237b7f3d166b1d9c6a.jpg)  
Figure 1: Research framework. DST spring-forward transitions serve as an exogenous shock to traffic safety. City-level police crash data (illustrative) and FARS national fatal crash data (primary) are analyzed using difference-in-differences with non-DST states as controls. Both analyses converge on a null total effect, while FARS reveals a robust +26% increase in morning (AM 6–10) fatal crashes. Robustness checks include bandwidth sensitivity, leave-one-out, randomization inference, placebo tests, and quasi-Poisson models.

## 2.2. Identification Challenges in DST Research

A fundamental methodological challenge pervades the DST–crash literature: because DST transitions affect all units within a time zone simultaneously, there is typically no untreated control group. The standard research design is a before–after comparison within a narrow window around the transition date, sometimes with day-of-week or year fixed effects but without a comparison group that does not experience the clock shift (Hausman and Rapson, 2018).

This design is vulnerable to seasonal confounding. The spring-forward transition occurs in early-to-mid March in the United States (second Sunday of March since 2007), a period characterized by rapid changes in temperature, precipitation, daylight duration, and driving patterns as winter transitions to spring. These factors independently affect crash risk: warming temperatures increase driving exposure; longer daylight hours change the distribution of driving across the day; spring break travel increases vehicle miles traveled. Without a control group, any change in crashes around the transition date could reflect these seasonal factors rather than the clock shift itself.

The severity of this concern can be appreciated by noting that Arizona and Hawaii are the only U.S. states (plus several territories) that do not observe DST. Arizona has been exempt since 1968 under provisions of the Uniform Time Act of 1966, which allowed states to opt out (Arizona State Legislature, 1968). Despite the existence of this natural control group for over half a century, no prior multi-city study of DST and police-reported crashes has incorporated a non-DST jurisdiction as a counterfactual. This gap is surprising and, as we demonstrate, consequential.

Pre-trend violations—systematic differences in outcome trajectories between the pre-treatment and post-treatment periods that are unrelated to treatment—are a particular concern. Roth, Sant'Anna, Bilinski and Poe (2023) emphasizes that passing a pre-trend test is necessary but not sufficient for the validity of DiD and event-study designs, and that researchers should be transparent about failures. As we document below, pre-trend tests fail in both our baseline (no control) and DiD specifications, underscoring the difficulty of achieving supportive evidence for clean causal identification in this setting even with a control group.

## 2.3. Causal Inference in Transportation Safety

The difference-in-differences framework has become a standard tool for policy evaluation in transportation research. Goodman-Bacon (2021) formalized the conditions under which staggered DiD with heterogeneous treatment effects produces valid estimates. Roth et al. (2023) synthesized the recent econometrics literature on DiD, providing guidance on pre-trend testing, parallel trends assumptions, and sensitivity analysis. In the transportation safety domain, Li and Graham (2016) used doubly robust estimation to evaluate the causal effects of 20 mph speed zones on road casualties in London. Zhai, Huang, Chen and Li (2022) combined propensity score matching with spatial DiD to evaluate citywide speed limit reductions in New York City. Ashenfelter and Greenstone (2004) exploited the 1987 federal permission to raise speed limits to estimate the value of a statistical life. DeAngelo and Hansen (2014) used variation in police enforcement intensity to estimate the causal effect of traffic enforcement on fatalities.

Table 1
Study cities and data coverage

<table><tr><td>City</td><td>DST Status</td><td>Obs.</td><td>Mean crashes/day</td><td>Latitude</td><td>Data source</td></tr><tr><td>New York City</td><td>DST</td><td>1,161</td><td>450.3</td><td> $40.7^{\circ}N$ </td><td>NYC OpenData</td></tr><tr><td>Chicago</td><td>DST</td><td>908</td><td>259.3</td><td> $41.9^{\circ}N$ </td><td>Chicago Data Portal</td></tr><tr><td>Los Angeles</td><td>DST</td><td>1,139</td><td>112.4</td><td> $34.1^{\circ}N$ </td><td>LAPD OpenData</td></tr><tr><td>Seattle</td><td>DST</td><td>1,204</td><td>28.4</td><td> $47.6^{\circ}N$ </td><td>Seattle GeoData</td></tr><tr><td>Boston</td><td>DST</td><td>946</td><td>10.3</td><td> $42.4^{\circ}N$ </td><td>Boston OpenData</td></tr><tr><td>Denver</td><td>DST</td><td>1,118</td><td>58.5</td><td> $39.7^{\circ}N$ </td><td>Denver Open Data</td></tr><tr><td>Tempe, AZ</td><td>No DST</td><td>1,159</td><td>12.8</td><td> $33.4^{\circ}N$ </td><td>Tempe OpenData</td></tr><tr><td>Total</td><td></td><td>7,635</td><td></td><td></td><td></td></tr></table>

Notes: Obs. refers to city-day observations in the analysis panel ( $\pm$ 14 days around each DST transition, 2012–2025). Mean crashes/day is the within-panel average. DST status indicates whether the city observes Daylight Saving Time.

These studies share a common feature that distinguishes them from the DST–crash literature: they all exploit geographic or temporal variation in treatment assignment, providing a control group that did not receive the policy change. Our contribution is to bring this standard methodological requirement to the DST–crash setting by including a jurisdiction that does not observe DST.

## 3. Data

## 3.1. Study Area

We study seven U.S. cities spanning a wide range of population sizes, climates, and geographic regions. Six cities observe DST (treatment group): New York City, Chicago, Los Angeles, Seattle, Boston, and Denver. One city does not observe DST (control group): Tempe, Arizona. Arizona has been exempt from DST since 1968 under the Uniform Time Act, observing Mountain Standard Time (UTC–7) year-round (Arizona State Legislature, 1968). Tempe therefore experiences the same seasonal changes in weather and daylight as the treatment cities but does not undergo the one-hour clock shift. Table 1 summarizes the characteristics of each city.

The choice of Tempe as the control city merits discussion. Arizona is the only state in the contiguous United States that does not observe DST, making it the natural source for a non-DST control. We use Tempe rather than Phoenix because Tempe provides openly accessible police-reported crash data at the daily level. Tempe is substantially smaller than the treatment cities (mean 12.8 crashes/day versus 28–450 in the treatment cities), which raises concerns about the reliability of the control group. We address this concern through multiple robustness checks, including leave-one-out analyses and randomization inference, and discuss the limitations of relying on a single small control city in Section 8.

## 3.2. Traffic Crash Data

We obtained police-reported motor vehicle collision records from the open data portals of all seven cities. The data include crash date and, for most cities, time of day (to the hour), enabling disaggregation into morning-commute (AM: 6:00–9:59) and afternoon-commute (PM: 4:00–6:59) windows. Together, the seven cities provide approximately 4.8 million police-reported crash records spanning 2012–2025, with coverage varying by city. We aggregate crashes to the city-day level for analysis.

## 3.3. Weather Data

Daily weather data were obtained from the Open-Meteo historical weather API for all seven city locations, including maximum and minimum temperature ( $^{\circ}$ C), total precipitation (mm), and maximum wind speed (km/h). Weather controls are included in robustness specifications to assess whether the DST effect (or lack thereof) is driven by contemporaneous weather variation.

## 3.4. Analysis Panel

For each of the 28 DST events (14 spring-forward, 14 fallback) in our 2012–2025 study period, we construct analysis windows of $\pm$ 14 days around the transition date. The panel includes both weekdays and weekends. With 7 cities, 28 events, and approximately 28 days per window, the analysis panel contains 7,635 city-day observations. The panel is unbalanced because some cities have shorter data coverage periods. Table 2 provides summary statistics.

## 4. Empirical Strategy

## 4.1. Baseline: Local Event Study Without Control Group

To facilitate comparison with the prior literature, we first estimate a specification that replicates the standard approach: a local event study using only DST-observing cities, with no control group. This specification takes the form:

Table 2  
Summary statistics for analysis panel

<table><tr><td>Variable</td><td>Mean</td><td>SD</td><td>Min</td><td>Max</td></tr><tr><td colspan="5">Panel A: Crash outcomes (city-day)</td></tr><tr><td>Total crashes/day</td><td>135.7</td><td>162.1</td><td>0</td><td>768</td></tr><tr><td>AM crashes (6–10)</td><td>26.3</td><td>32.8</td><td>0</td><td>165</td></tr><tr><td>PM crashes (4–7)</td><td>28.9</td><td>35.0</td><td>0</td><td>168</td></tr><tr><td colspan="5">Panel B: Weather controls</td></tr><tr><td>Max temperature (°C)</td><td>15.2</td><td>8.9</td><td>-12</td><td>42</td></tr><tr><td>Precipitation (mm)</td><td>2.8</td><td>7.6</td><td>0</td><td>95</td></tr><tr><td colspan="5">Panel C: Panel structure</td></tr><tr><td>Total observations</td><td colspan="4">7,635 city-day</td></tr><tr><td>Cities</td><td colspan="4">7 (6 DST + 1 non-DST)</td></tr><tr><td>DST events</td><td colspan="4">28 (14 spring + 14 fall)</td></tr><tr><td>Study period</td><td colspan="4">2012–2025</td></tr></table>

Notes: Statistics computed over the full analysis panel (2012–2025). Weather data from NOAA.

$$
Y _ {c t} = \alpha + \beta \cdot P o s t _ {t} + \delta_ {d o w} + \gamma_ {c y} + \varepsilon_ {c t}\tag{1}
$$

where $Y_{ct}$ is the daily crash count for city c on day t; $Post_{t} = 1$ (day is in the first post-transition workweek); $\delta_{dow}$ are day-of-week fixed effects; and $\gamma_{cy}$ are city×year fixed effects. Standard errors are clustered at the city×year level. This specification corresponds to the design used in most prior DST–crash studies and serves as a replication benchmark.

## 4.2. City-Level DiD with Non-DST Control (Illustrative)

We next introduce Tempe, AZ as a control group in a standard DiD framework. We present this city-level analysis as illustrative rather than as our primary causal evidence, because—as we document below—pre-trend tests fail in both the baseline and DiD specifications, and placebo tests reveal imperfect parallel trends even with the control group. The city-level analysis nonetheless serves an important pedagogical purpose: it demonstrates how including a non-DST control group changes the standard finding, motivating the national FARS analysis (Section 7) where identification is more credible. The specification takes the form:

$$
\begin{array}{r} Y _ {c t} = \alpha + \beta_ {1} \cdot P o s t _ {t} + \beta_ {2} \cdot D S T _ {c} \\ + \beta_ {3} \cdot (P o s t _ {t} \times D S T _ {c}) \\ + \delta_ {d o w} + \gamma_ {c} + \lambda_ {y} + \varepsilon_ {c t} \end{array}\tag{2}
$$

where $DST_{c} = 1$ (city c observes DST) distinguishes treatment cities from the control (Tempe); $Post_{t}$ indicates the post-transition period; and $\beta_{3}$ is the DiD estimator capturing the differential change in crashes for DST cities relative to the non-DST control. The model includes city fixed effects $\gamma_{c}$ , year fixed effects $\lambda_{y}$ , and day-of-week fixed effects $\delta_{dow}$ . Standard errors are clustered at the city×year level.

The identifying assumption is that, absent the DST clock shift, crash trends in the treatment cities and the control city would have evolved in parallel within the analysis window. The coefficient $\beta_{3}$ therefore captures the causal effect of the DST transition on crashes, net of common seasonal trends.

## 4.3. Event Study Specification

To examine pre-trends and the dynamics of the treatment effect, we estimate an event-study version of the DiD:

$$
Y _ {c t} = \alpha + \sum_ {k \neq - 1} \theta_ {k} \cdot (\mathbf {1} [ t = k ] \times D S T _ {c}) + \pmb {\delta} _ {d o w} + \pmb {\gamma} _ {c} + \lambda_ {y} + \varepsilon_ {c t}\tag{3}
$$

where k indexes days relative to the DST transition and k = -1 is the reference period. The coefficients $\theta_{k}$ for k < 0 provide a test of the parallel trends assumption: if the assumption holds, pre-treatment coefficients should be jointly insignificant.

## 4.4. Additional Specifications

To assess robustness to functional form, we estimate several alternative specifications. First, a log specification with $\ln(Y_{ct} + 1)$ as the dependent variable. Second, a percentage deviation specification, where the dependent variable is the percentage deviation of $Y_{ct}$ from its city×event mean. Third, a crash rate specification using crashes per 100,000 population as the dependent variable. Fourth, a triple-difference specification that interacts the DiD with a weekday indicator, testing whether the DST effect differs between weekdays (when commute-related exposure is highest) and weekends. The triple-difference coefficient $\beta_{4}$ on the interaction $Post_{t} \times DST_{c} \times Weekday_{t}$ is added to the base DiD specification (Eq. 2).

## 4.5. Inference

Standard errors are clustered at the city×year level throughout. As a robustness check on inference, we conduct randomization inference (Fisher, 1935): we randomly permute the treatment indicator (DST vs. non-DST) across cities 1,000 times, re-estimate the DiD, and construct a permutation p-value as the fraction of placebo estimates that exceed the actual estimate in absolute value. We also estimate a quasi-Poisson model as a count-data alternative.

## 4.6. Multiple Comparisons and Pre-Specification

We examine three outcome families (total, AM, PM crashes) across two transition types (spring-forward, fallback), yielding up to six primary comparisons. We additionally test these at the national level (FARS), bringing the effective number of comparisons to approximately four for the FARS analysis (spring total, spring AM, spring PM, fall total). We did not pre-register the AM outcome as our primary hypothesis; our initial focus was on total crashes. The AM finding emerged from exploratory time-of-day disaggregation.

To address the resulting multiplicity concern, we report Bonferroni-adjusted p-values for the key FARS finding: the AM spring-forward effect has an unadjusted p = 0.0065, yielding a Bonferroni-adjusted $p = 0.0065 \times 4 = 0.026$ (correcting for four FARS comparisons), which remains significant at the 5% level. The Holm–Bonferroni sequential procedure yields the same adjusted p = 0.026 for spring AM (the most significant outcome in the family). Spring AM is the only outcome to survive either correction. We acknowledge that the AM finding, while robust to multiplicity correction, was not pre-specified, and readers should weigh it accordingly.

<table><tr><td>Design element</td><td>Specification</td></tr><tr><td>Design</td><td>Difference-in-differences with non-DST control</td></tr><tr><td>Treatment group</td><td>6 DST cities (NYC, Chicago, LA, Seattle, Boston, Denver)</td></tr><tr><td>Control group</td><td>1 non-DST city (Tempe, AZ)</td></tr><tr><td>Treatment</td><td>DST spring-forward / fall-back (federal law)</td></tr><tr><td>Analysis bandwidth</td><td>±14 days (primary); ±7, 10, 21 (sensitivity)</td></tr><tr><td>Unit of observation</td><td>City-day (N = 7,635)</td></tr><tr><td>Fixed effects</td><td>City + year + day-of-week</td></tr><tr><td>Clustering</td><td>City×year</td></tr><tr><td>Inference robustness</td><td>Randomization inference, quasi-Poisson</td></tr></table>

Notes: DiD = difference-in-differences.

Table 3 summarizes the research design.

## 5. Results

## 5.1. Replicating Prior Findings: Without a Control Group

We begin by replicating the standard finding from the prior literature using a specification with no control group. Restricting the sample to three large cities (NYC, Chicago, LA) and estimating Eq. (1), we find that the spring-forward transition is associated with +7.83 additional crashes per day (+2.9%, p = 0.002). This estimate is consistent in sign and magnitude with the prior literature: Smith (2016) estimated 5–7% for fatal crashes, and Fritz et al. (2020) reported a pooled OR of 1.06 (approximately 6%) across studies. Table 4 (Panel A) reports this replication result.

However, even in this replication, there are warning signs. The pre-trend F-test yields $F = 4.96 (p = 0.0001)$ , decisively rejecting the null of no pre-existing differential trends. This pre-trend failure indicates that crash counts were already changing systematically before the DST transition, consistent with seasonal confounding in March.

## 5.2. City-Level DiD with Non-DST Control (Illustrative)

Panel B of Table 4 presents the city-level DiD estimates (Eq. 2) using all seven cities with Tempe as the control. We emphasize that these estimates are illustrative: pre-trend tests fail (F = 3.29, p = 0.0004; see Section 5.4), and placebo tests reveal that the parallel trends assumption is imperfectly satisfied even with the Tempe control (Section 6).

Nonetheless, the pattern is informative. The spring-forward DiD coefficient is -0.30 crashes per day (-0.2%, p = 0.916)—negligibly small and statistically indistinguishable from zero. Adding weather controls does not change the conclusion (-0.51, -0.3%, p = 0.856).

We reiterate that these city-level results should be interpreted as motivating evidence for the FARS analysis rather than as standalone causal estimates, given the pre-trend failures and significant placebos documented in Section 6.

The fall-back transition is also null in the DiD specification: -1.82 crashes per day (-1.1%, p = 0.376).

The contrast between Panel A and Panel B is suggestive but not conclusive given the pre-trend failures. The standard approach, which lacks a control group, produces a significant positive effect consistent with prior literature. The DiD approach produces a null. This pattern—while not meeting the parallel trends requirement for clean causal identification—motivates our primary FARS analysis (Section 7), where a larger and more representative control group yields credible identification.

## 5.3. Time-of-Day Heterogeneity

Disaggregating by time of day reveals a nuanced pattern. In the DiD specification, AM crashes (6:00–9:59) show a marginally significant decrease of -1.30 per day (-5.0%, p = 0.059), while PM crashes (4:00–6:59) show a positive but insignificant coefficient of +1.07 (+3.7%, p = 0.126). The AM result is in the opposite direction to what the sleep-deprivation hypothesis would predict and may reflect a mechanical redistribution of traffic timing due to the clock shift rather than a change in crash frequency per trip. The PM result is directionally consistent with cumulative fatigue but is not statistically significant.

Neither time-of-day result survives standard multiple-testing corrections, and we caution against over-interpreting sub-group effects. The key finding remains the precisely estimated null for total crashes.

## 5.4. Event Study Evidence

Fig. 2 displays the event-study coefficients from Eq. (3), plotting day-by-day DiD coefficients relative to day -1. The post-transition coefficients fluctuate around zero with no systematic upward shift, consistent with the null DiD estimate. However, the pre-treatment coefficients also show substantial variation, and the joint F-test for the pre-period yields F = 3.29 (p = 0.0004), rejecting the parallel trends assumption.

This pre-trend failure is a limitation even for our preferred DiD specification. It indicates that, despite the inclusion of the Tempe control, crash trends in DST and non-DST cities do not evolve perfectly in parallel within the $\pm14$ -day window. This could reflect city-specific seasonal patterns (e.g., different timing of spring weather onset across latitudes) or noise from the small control group. We note, however, that the pre-trend failure is substantially less severe in the DiD specification (F = 3.29) than in the no-control baseline (F = 4.96), suggesting that the Tempe control absorbs a meaningful portion of the common seasonal trend.

Table 4
Main results: Spring-forward DST effect on daily crashes

<table><tr><td></td><td>Coef.</td><td>% Change</td><td>SE</td><td>p-value</td><td>N</td></tr><tr><td colspan="6">Panel A: Without control group (3 cities, replication of standard approach)</td></tr><tr><td>Total crashes</td><td>+7.83***</td><td>+2.9%</td><td>2.54</td><td>0.002</td><td>1,061</td></tr><tr><td>AM crashes (6–10)</td><td>-0.61</td><td>-1.2%</td><td>1.20</td><td>0.615</td><td>1,061</td></tr><tr><td>PM crashes (4–7)</td><td>+2.69***</td><td>+4.7%</td><td>1.02</td><td>0.008</td><td>1,061</td></tr><tr><td colspan="6">Panel B: DiD with Tempe control (7 cities, illustrative DiD specification)</td></tr><tr><td>Total crashes</td><td>-0.30</td><td>-0.2%</td><td>2.82</td><td>0.916</td><td>2,568</td></tr><tr><td>AM crashes (6–10)</td><td>-1.30*</td><td>-5.0%</td><td>0.69</td><td>0.059</td><td>2,568</td></tr><tr><td>PM crashes (4–7)</td><td>+1.07</td><td>+3.7%</td><td>0.70</td><td>0.126</td><td>2,568</td></tr><tr><td>Total (+ weather)</td><td>-0.51</td><td>-0.3%</td><td>2.82</td><td>0.856</td><td>2,568</td></tr><tr><td colspan="6">Panel C: Fall-back (DiD with Tempe control)</td></tr><tr><td>Total crashes</td><td>-1.82</td><td>-1.1%</td><td>2.06</td><td>0.376</td><td>2,582</td></tr></table>

Notes: \*\*\* p < 0.01, \*\* p < 0.05, \* p < 0.10. Panel A: OLS with city×year and day-of-week FE, 3 cities (NYC, Chicago, LA), no control group. Panels B–C: DiD with city, year, and day-of-week FE; Tempe AZ as non-DST control; 7 cities. SE clustered at city×year level. Bandwidth: ±14 days. Shaded rows highlight key null results with the non-DST control.

![](images/4f0e246542c9d6234dbd74dd9ca13f0debfed8a2cbae3875709f8cf518ac8334.jpg)  
Figure 2: Event study: day-by-day DiD coefficients relative to day -1 for the spring-forward transition. Gray markers indicate pre-transition period; colored markers indicate post-transition period. Shaded bands are 95% confidence intervals. Pre-trend F = 3.29, p = 0.0004. The post-period coefficients fluctuate around zero, consistent with the null aggregate DiD estimate.

## 5.5. Spring–Fall Interaction

We test whether the spring-forward and fall-back effects differ by estimating a pooled specification with a spring×post interaction. The triple interaction (spring × post × DST) is statistically significant (p = 0.043), suggesting that the spring and fall transitions have differential effects on crashes. However, given that neither individual season shows a significant DiD effect (spring: p = 0.916; fall: p = 0.376), we interpret this interaction cautiously. Comparing two null effects and finding that they “differ” is not strong evidence of a treatment effect (Gelman and Stern, 2006).

Robustness: Alternative functional forms (spring-forward, DiD with Tempe control)

<table><tr><td>Specification</td><td>Coef.</td><td>% or units</td><td>p-value</td><td>N</td></tr><tr><td>Baseline (levels)</td><td>-0.30</td><td>-0.2%</td><td>0.916</td><td>2,568</td></tr><tr><td>Log(Y + 1)</td><td>+0.011</td><td>+1.1%</td><td>0.807</td><td>2,568</td></tr><tr><td>Pct. deviation from city-event mean</td><td>+2.07</td><td>pp</td><td>0.568</td><td>2,568</td></tr><tr><td>Crash rate (per 100k pop.)</td><td>-0.009</td><td>rate</td><td>0.823</td><td>2,568</td></tr><tr><td>Triple-diff (weekday × DST × post)</td><td>+0.114</td><td>crashes</td><td>0.958</td><td>2,568</td></tr><tr><td>Triple-diff AM</td><td>-1.272</td><td>crashes</td><td>0.078</td><td>2,568</td></tr></table>

Notes: All specifications include city, year, and day-of-week FE with Tempe AZ as non-DST control. SE clustered at cityxyear level.

## 6. Robustness

## 6.1. Alternative Functional Forms

Table 5 reports results from alternative functional form specifications. The log specification yields an estimate of +0.011 (+1.1%, p = 0.807). The percentage deviation from city-event mean yields +2.07 percentage points (p = 0.568). The crash rate per 100,000 population yields -0.009 (p = 0.823). All are null. The weekend–weekday triple-difference yields a weekday interaction of +0.114 (p = 0.958), also null, though the AM triple-difference is marginally significant (-1.272, p = 0.078).

## 6.2. Bandwidth Sensitivity

Fig. 3 and Table 6 report results across alternative bandwidths ( $\pm7$ , 10, 14, 21 days). The DiD estimate with the Tempe control is null at bw = 10, 14, and 21, though marginally significant and positive at bw = 7 (+4.51, p = 0.081). The sign instability across bandwidths (positive at bw = 7, near zero or negative at wider windows) suggests that the bw = 7 result is noise rather than a robust effect. By contrast, the no-control specification is significant at bw = 14 and bw = 21 but not at bw = 7 or bw = 10, and the coefficient grows monotonically with bandwidth—a pattern diagnostic of seasonal confounding rather than a genuine treatment effect.

Bandwidth sensitivity: old spec (no control) vs. new spec (DiD with Tempe)

<table><tr><td></td><td colspan="2">No control (3 cities)</td><td colspan="2">DiD with Tempe (7 cities)</td></tr><tr><td>Bandwidth</td><td>Coef.</td><td>p-value</td><td>Coef.</td><td>p-value</td></tr><tr><td>±7 days</td><td>+2.5</td><td>0.648</td><td>+4.51*</td><td>0.081</td></tr><tr><td>±10 days</td><td>+5.4</td><td>0.062</td><td>-0.02</td><td>0.995</td></tr><tr><td>±14 days</td><td>+7.8***</td><td>0.002</td><td>-0.30</td><td>0.916</td></tr><tr><td>±21 days</td><td>+16.7***</td><td>&lt; 0.001</td><td>+0.005</td><td>0.999</td></tr></table>

Notes: \*\*\* p < 0.01, \* p < 0.10. Old: 3 cities, city×year + DOW FE. New: 7 cities with Tempe AZ, city + year + DOW FE.

![](images/7331c73d11ac9b32169eb825773a78f01b2087ccbf24db05a61bc6df9cc79cd0.jpg)  
Figure 3: Bandwidth sensitivity. Left: old specification (no control group)—the coefficient grows monotonically with bandwidth, consistent with seasonal confounding. Right: DiD specification with Tempe control—the coefficient remains near zero at all bandwidths.

## 6.3. Leave-One-Out City Analysis

Fig. 4 reports results from leave-one-out analyses, where we re-estimate the DiD after dropping each city in turn. The DiD estimate remains null regardless of which city is excluded. This contrasts sharply with the no-control specification, where dropping Chicago renders the estimate insignificant ( $p = 0.12$ ). The robustness of the DiD null to city exclusion strengthens our confidence that the null result is not an artifact of any single city's idiosyncratic patterns.

## 6.4. Randomization Inference

To address concerns about inference with a small number of clusters, we conduct randomization inference by randomly permuting the DST/non-DST assignment across cities 1,000 times. The randomization inference p-value is 0.868, confirming that the observed DiD estimate is well within the range of placebo estimates. This provides strong evidence that the null result is not an artifact of particular clustering or inference choices.

![](images/13646a34658b8b82513003ad83fd731ece9cebfb6d9fb360dae955015d66e7c6.jpg)  
Figure 4: Leave-one-out analysis: DiD coefficient after dropping each city in turn. All estimates remain null, indicating that no single city drives the result.

## 6.5. Placebo Tests

We conduct placebo tests by estimating the DiD at shifted “treatment” dates ( $\pm7$ , $\pm14$ , $\pm21$ , $\pm28$ days from the actual DST date). Of four placebo dates tested, three produce statistically significant DiD estimates. This is a concern: if the research design were clean, placebo dates should produce null estimates. The significant placebos indicate that even with the Tempe control, the parallel trends assumption is imperfectly satisfied, likely because Tempe’s crash trends do not perfectly mirror those of the treatment cities at all calendar dates. While this is a design limitation, it does not rescue the DST effect—the actual DST date produces a null estimate while several non-DST dates produce significant ones, which is the opposite of what would be expected if DST causally affected crashes.

## 6.6. Summer Placebo Tests

As an additional diagnostic, we estimate the DiD specification using non-DST Sundays during summer months as placebo “treatment” dates. If the research design is clean, these placebo dates—which involve no clock change—should produce null estimates. We test four summer Sundays: the 1st Sunday of May, the 2nd Sunday of June, the 3rd Sunday of July, and the 1st Sunday of August. Of the four, three produce statistically significant DiD estimates: May (+9.55, +6.3%, p < 0.001), June (+5.70, +3.6%, p = 0.007), and July (+5.57, +3.5%, p = 0.048). Only August is insignificant (-3.35, -2.1%, p = 0.168).

These results are a serious concern for the city-level DiD specification. The fact that arbitrary summer dates produce significant “effects” comparable in magnitude to the DST literature’s reported effects (2–6%) indicates that the Tempe control does not adequately absorb city-specific seasonal trends even outside the March/November DST windows. This reinforces our decision to treat the city-level analysis as illustrative rather than as primary causal evidence, and underscores the importance of the FARS national analysis where the two-state control group provides more credible identification.

City-Level Heterogeneity: No Individual City Shows Significant Increase  
![](images/225a7128366025324c3b938ef0bc87e9a77ddb2807fb57bd16f9254140cd1dd7.jpg)  
Figure 5: City-level heterogeneity in the DiD spring-forward effect. No individual city shows a significant positive DST effect once the Tempe control is included.

## 6.7. Quasi-Poisson Specification

Because crash counts are non-negative integers, we re-estimate the main specification using a quasi-Poisson model. The estimated incidence rate ratio for the spring-forward DiD interaction is not statistically significant, confirming the OLS null result. Fig. 7 summarizes all city-level DiD estimates across specifications in a forest plot; nearly all produce null estimates.

## 6.8. City-Level Heterogeneity

Fig. 5 presents city-level DiD estimates. No individual city shows a statistically significant positive DST effect in the DiD specification. This is a notable finding: even Chicago, which dominates the no-control pooled estimate (+16.3, p = 0.001 in the old specification), shows no significant DiD effect once the Tempe control is introduced.

## 6.9. Raw Data Visualization

Fig. 6 displays the raw crash data around DST transition dates for all seven cities, illustrating the seasonal patterns that motivate the need for a control group.

## 7. Primary Analysis: FARS National Fatal Crash Data

Given the identification limitations of the city-level analysis (pre-trend failures, single small control city, significant placebos), our primary causal evidence comes from the Fatality Analysis Reporting System (FARS), which records every fatal motor vehicle crash in the United States. The FARS analysis covers 375,658 fatal crashes across all 51 states (including Washington, D.C.) from 2012 to 2022. Crucially, two states—Arizona and Hawaii—do not observe

DST, providing a substantially larger and more representative control group than the city-level analysis. As we document below, the FARS event study passes the pre-trend test, providing more credible identification than the city-level analysis.

We estimate the same DiD specification (Eq. 2) at the state-day level, with state and year fixed effects, comparing the 49 DST-observing states to the 2 non-DST states in a ±14-day window around each transition. Standard errors are clustered at the state level ( $N_{\text{clusters}} = 51$ ). Table 7 summarizes the main FARS results. We define the post-transition period as days 1–14 after the DST transition date, and the pre-period as days 1–14 before.

Total fatal crashes: null. The spring-forward DiD coefficient for total fatal crashes is +0.003 per state-day (+0.2%, 95% CI: [-0.10, +0.11], p = 0.954; N = 16,269), confirming the city-level null with national data. The $R^{2}$ of 0.68 indicates that state and time fixed effects explain substantial variation in fatal crash counts.

Morning fatal crashes: significant increase. The DiD coefficient for AM (6:00–10:00) fatal crashes is +0.056 per state-day (+25.9%, 95% CI: [+0.015, +0.097], p = 0.007), representing a statistically significant increase in morning fatal crashes after the spring-forward transition. This effect is robust to the inclusion of non-DST controls: in the pre-post specification without controls, the AM estimate is +0.033 (+15.0%, p < 0.001). The DiD estimate is larger in magnitude than the pre-post estimate, indicating that the control group, if anything, strengthens rather than attenuates this finding.

PM and fall: null. PM (4:00–7:00 PM) fatal crashes show no significant change (-0.014, p = 0.435). The fallback transition is also null with the control group (-0.008, p = 0.834). Notably, the fall-back result without controls is highly significant (-0.097, p = 0.0003), illustrating how seasonal confounding can generate spurious effects in before-after designs—exactly the mechanism we identify in the city-level analysis.

Pre-trends validated for total crashes. Unlike the city-level analysis, the FARS event study passes the pre-trend test for total fatal crashes (F = 0.73, p = 0.725), with all 13 pre-period coefficients individually insignificant and clustered tightly around zero (Fig. 8). This provides confidence that the parallel trends assumption is satisfied for total fatal crashes in the national data, likely because the two-state control group (AZ + HI) provides a more representative counterfactual than a single small city. We have now also conducted an AM-specific pre-trend test, which yields F = 0.90 (p = 0.559) across 13 pre-periods—consistent with the parallel trends assumption for the morning outcome and addressing the concern that total-crash pre-trends may not speak to AM-specific identification.

Fig. 9 compares the DiD estimates (with AZ/HI control) to simple pre-post estimates (DST states only) across four outcomes. The contrast is instructive: for total crashes and fall-back, the controls eliminate spurious effects; for AM crashes, the effect persists and strengthens with controls.

Table 7

![](images/3895be56225448562db63311b3dd466c6b3bcf29ff379905afa27752a95b24cc.jpg)

![](images/6f6e8edd64d3ea5698a9215aff971e8c3bb7088e247b3fe3e7c8953c9128a65a.jpg)  
Figure 6: Raw crash counts around DST transition dates. The vertical dashed line marks the transition date. Visual inspection reveals seasonal trends in crash counts that are common across cities, highlighting the importance of a control group for credible identification.

![](images/5010dd62bee4154bf1cbe714a1631048852db2656164512af470f73075a41b7c.jpg)  
Figure 7: Forest plot of all DiD estimates across specifications. Filled markers indicate p < 0.05; open markers indicate non-significant. Nearly all specifications produce null estimates, with the exception of the no-control replication.

## 7.1. AM-Specific Robustness

Given that the morning fatal crash count increase is the primary policy-relevant finding of the FARS analysis, we conduct a comprehensive set of robustness checks specific to the AM outcome. All tests use the same DiD framework (Eq. 2) at the state-day level with AZ and HI as non-DST controls. Fig. 10 displays the full AM event-study coefficient plot.

FARS national results: Spring-forward DiD with non-DST controls (AZ + HI)

<table><tr><td>Outcome</td><td>Coef.</td><td>% Change</td><td>95% CI</td><td>p-value</td><td>N</td></tr><tr><td colspan="6">Panel A: Spring-forward</td></tr><tr><td>Total fatal crashes</td><td>+0.003</td><td>+0.2%</td><td>[-0.10, +0.11]</td><td>0.954</td><td>16,269</td></tr><tr><td>AM fatal (6-10)</td><td>+0.056***</td><td>+25.9%</td><td>[+0.015, +0.097]</td><td>0.007</td><td>16,269</td></tr><tr><td>PM fatal (4-7)</td><td>-0.014</td><td>-3.8%</td><td>[-0.050, +0.022]</td><td>0.435</td><td>16,269</td></tr><tr><td colspan="6">Panel B: Fall-back</td></tr><tr><td>Total fatal crashes</td><td>-0.008</td><td>-0.5%</td><td>[-0.084, +0.068]</td><td>0.834</td><td>16,371</td></tr><tr><td colspan="6">Panel C: Pre-trend tests (F-statistic, 13 pre-periods)</td></tr><tr><td>Total crashes</td><td colspan="3">F = 0.73</td><td>0.725</td><td></td></tr><tr><td>AM crashes (6-10)</td><td colspan="3">F = 0.90</td><td>0.559</td><td></td></tr></table>

Notes: \*\*\* p < 0.01. DiD with state and year FE; AZ and HI as non-DST controls. SE clustered at state level ( $N_{clusters} = 51$ ). Bandwidth: ±14 days. 95% CI computed from robust clustered SE. Shaded row highlights the key AM finding.

AM pre-trend test. The joint F-test for the 13 pre-period AM-specific event-study coefficients yields F = 0.90 (p = 0.559), decisively failing to reject the null of no differential pre-trends. This is consistent with the parallel trends assumption for the morning outcome and responds to the concern that the total-crash pre-trend test does not guarantee identification for AM crashes specifically.

Bandwidth sensitivity (exploratory). Table 8 reports the AM DiD estimate across four bandwidths. These additional bandwidth results are not part of the pre-specified multiplicity family and should be read as exploratory evidence. The effect is statistically significant at every bandwidth tested: bw = 7 days yields +35% (p < 0.001); bw = 10 gives +28% (p < 0.001); bw = 14 gives +26% (p = 0.007); and bw = 21 gives +17% (p < 0.001). Notably, the point estimate is larger at narrower windows, with the magnitude declining monotonically as the bandwidth widens. This pattern is the opposite of what seasonal confounding would produce (which inflates estimates at wider windows) and is consistent with an acute effect concentrated in the days immediately following the spring-forward transition, when sleep deprivation is most severe.

AM bandwidth sensitivity: spring-forward FARS DiD (6–10 AM fatal crashes)

<table><tr><td>Bandwidth</td><td>Coef.</td><td>% Effect</td><td>SE</td><td>p-value</td><td>N</td></tr><tr><td>±7 days</td><td>+0.076</td><td>+35%</td><td>0.014</td><td>&lt;0.001</td><td>8,415</td></tr><tr><td>±10 days</td><td>+0.062</td><td>+28%</td><td>0.014</td><td>&lt;0.001</td><td>11,781</td></tr><tr><td>±14 days</td><td>+0.056</td><td>+26%</td><td>0.021</td><td>0.007</td><td>16,269</td></tr><tr><td>±21 days</td><td>+0.038</td><td>+17%</td><td>0.009</td><td>&lt;0.001</td><td>24,123</td></tr></table>

Notes: DiD with AZ and HI as non-DST controls. SE clustered at state level ( $N_{clusters} = 51$ ). Outcome: daily AM (6–10) fatal crashes per state.
Shaded cells highlight the monotonically declining effect pattern, consistent with an acute sleep-deprivation mechanism.

Placebo date tests. We test four shifted placebo transition dates for the AM outcome. Three of four placebo shifts produce null results: shift -14 days (p = 0.113), shift -7 days (p = 0.092), and shift +7 days (p = 0.577). Only the shift +14 days is significant (p = 0.008, -38%), and we acknowledge this as a genuine limitation. However, several features of this failed placebo are informative. First, the +14-day shift places the “fake DST” window in late March, a period when spring break travel patterns and end-of-month calendar effects may create independent variation in morning crash counts unrelated to the actual clock change. Second, and more importantly, the direction of the +14-day placebo (-38%) is the opposite of the real spring-forward effect (+26%): where the actual transition increases morning fatal crash counts, the +14-day placebo reduces them. This directional reversal argues strongly against the interpretation that the significant placebo reflects a failure of identification—if both the treatment and placebo were capturing the same confound, we would expect effects in the same direction. Instead, the opposite signs suggest the +14-day window is detecting a distinct, transient seasonal phenomenon. This is the only failed placebo out of four tested. Three null placebos, combined with the directional reversal at +14 days, support the specificity of the AM effect to the actual DST transition date, while the single failed placebo tempers our confidence and is flagged as an open limitation.

Control state exclusion. Dropping Arizona and retaining only Hawaii as the control yields a spring AM estimate of +14% (p = 0.001). Dropping Hawaii and retaining only Arizona yields +37% (p < 0.001). The AM result survives the exclusion of either control state individually, ruling out the possibility that the finding is driven by a single idiosyncratic non-DST state.

![](images/cc97c1a16d3f0f154568bbbd53763d41e3daab72f9380cd60a7015a852f3a802.jpg)  
Figure 8: FARS event study: day-by-day DiD coefficients for spring-forward total fatal crashes. The reference period is day -1. All pre-period coefficients are insignificant and close to zero (pre-trend $F = 0.73$ , $p = 0.725$ ), validating the parallel trends assumption. Post-period coefficients also fluctuate around zero, consistent with the null aggregate DiD estimate ( $p = 0.954$ ). Data: 375,658 fatal crashes across 51 states, 2012–2022; AZ and HI serve as non-DST controls.

Fall symmetry (exploratory). As a further specification check—not part of the multiplicity-corrected family and therefore treated as exploratory—we estimate the AM DiD for the fall-back transition. Fall AM fatal crashes show a directionally symmetric $-38\%$ (p = 0.069): when clocks fall back and workers gain a morning hour of light, morning fatal crashes decline. The effect is marginally significant despite the pre-trend concern for the fall AM specification (F = 2.37, p = 0.015), and should be interpreted cautiously; nonetheless, the directional symmetry with the spring finding is consistent with a sleep-timing mechanism. For completeness, fall PM fatal crashes show $+35\%$ (p < 0.001), consistent with the hypothesis that fall-back shifts driving into darker evening hours, increasing PM crash frequency (also exploratory). These exploratory fall results are not included in the multiplicity-corrected family and should not be treated as confirmatory evidence.

Multiplicity correction. Formally correcting for the family of four FARS primary outcomes (spring total, spring AM, spring PM, fall total), the spring AM Bonferroni-adjusted p-value is $0.007 \times 4 = 0.026$ , significant at the 5% level. The Holm–Bonferroni sequential procedure yields the same adjusted p = 0.026 for spring AM (the most significant outcome, ranked first). Spring AM is the only outcome to survive either correction; all other FARS outcomes have adjusted $p \geq 1.0$ . This confirms that the morning effect is robust to conservative multiplicity control.

![](images/ae9edf7be8da225a9e55eebf0cdf21ee2c472ed6daf82ace949eed2a8002f11c.jpg)  
Figure 9: FARS: comparison of DiD estimates (with AZ/HI non-DST control) versus simple pre-post estimates (DST states only). For total crashes (spring and fall), the control group eliminates spurious effects. For AM fatal crashes, the effect persists and strengthens with controls (+25.9%, p = 0.007), indicating a robust increase in morning fatal crash counts. The fall-back “effect” (p = 0.0003 without controls) vanishes with the control group (p = 0.834), illustrating seasonal confounding.

## 8. Discussion

## 8.1. Reconciling with Prior Literature

Our central finding—that the DST crash effect vanishes with a control group—may appear to contradict a substantial body of prior research. We believe the reconciliation is straightforward: most prior studies lack a proper control group and therefore conflate seasonal trends with the DST effect.

The standard design in the DST–crash literature compares crash outcomes in a short window before and after the transition. In March, crash counts typically exhibit an upward seasonal trend driven by increasing driving exposure (longer daylight, improving weather, spring break travel) and other factors. Without a control group that experiences the same seasonal trend but not the clock shift, this upward trend is attributed to DST. Our finding that the effect disappears when a non-DST control is introduced is exactly what one would expect if the prior “effect” were driven by seasonal confounding.

The study by Smith (2016) merits separate discussion because it employs a different identification strategy, exploiting the 2007 extension of DST dates rather than geographic variation in DST adoption. Smith's design compares crash rates in weeks that were newly covered by DST (after the 2007 policy change) to the same calendar weeks in prior years. This is a more credible approach than simple before-after comparisons, but it still relies on temporal variation (before vs. after the policy change) rather than geographic variation (DST vs. non-DST jurisdictions). Our finding does not directly contradict Smith's estimates, which pertain to fatal crashes and a different time period, but it does suggest that the magnitude of the DST effect may be smaller than the $5 - 7\%$ estimated for fatal crashes.

FARS AM Event Study: Spring DST and Morning (6–10 AM) Fatal Crashes (51 states, 2012–2022, AZ+HI as control)

![](images/76797807441533af97d7d128ac231c1275a485848ab53bc487e5e9ba478e5ae7.jpg)  
Figure 10: FARS AM event study: day-by-day DiD coefficients for spring-forward morning (6–10 AM) fatal crashes. The reference period is day -1. Pre-period coefficients are tightly clustered around zero (pre-trend $F = 0.90$ , $p = 0.559$ ), consistent with the AM-specific parallel trends assumption. Post-period coefficients show no persistent upward trend, consistent with the aggregate DiD estimate reflecting an acute rather than sustained increase in morning fatal crash counts. Day +14 (orange) is a significant negative outlier (-38%, $p = 0.008$ ): the fake-DST window falls in late March, a period associated with spring break travel and end-of-month calendar effects that likely produce independent downward variation. Critically, the direction of the +14-day placebo is the opposite of the real spring-forward effect (+26%), arguing against a common confound. Pink markers indicate individually significant days; blue markers indicate non-significant days. Data: 375,658 fatal crashes across 51 states, 2012–2022; AZ and HI serve as non-DST controls.

Our results are consistent with the meta-analytic evidence of Fritz et al. (2020), who reported a pooled odds ratio of 1.06 (6%)—a small effect that includes many estimates from studies without control groups. If the true effect were closer to zero, as our DiD suggests, the meta-analytic estimate would be biased upward by the inclusion of confounded before–after studies. Our results are also consistent with the heterogeneity documented by Carey and Sarma (2017), whose systematic review found inconsistent results across studies.

## 8.2. Reconciling the City–FARS AM Conflict

A striking finding of this paper is that the city-level and FARS AM results go in opposite directions: city-level AM crashes decrease by 5.0% (p = 0.059) while FARS AM fatal crashes increase by 26% (p = 0.007). We do not claim that FARS “validates” the city-level findings—it clearly does not for the AM outcome. Instead, we offer several possible explanations for this directional conflict:

1. Severity composition. City-level data capture all police-reported crashes, the vast majority of which are minor (fender benders, property-damage-only). FARS captures only crashes involving at least one fatality. The spring-forward sleep disruption may reduce minor morning crashes (e.g., because fewer drowsy drivers attempt the commute, reducing exposure) while simultaneously increasing the severity of crashes that do occur (e.g., because impaired reaction times make crashes more likely to be fatal). This is consistent with evidence that sleep deprivation disproportionately affects the most severe outcomes (Dinges, Pack, Williams, Gillen, Powell, Ott, Aptowicz and Pack, 1997).

2. City sample composition. The city-level sample is dominated by large, dense cities (NYC, Chicago, LA) where commute patterns, public transit usage, and speed profiles differ markedly from the national average. Morning crashes in dense urban areas may respond differently to the clock shift than morning crashes on high-speed rural highways, which dominate FARS fatalities.

3. Identification credibility. The city-level AM estimate fails pre-trend tests and relies on a single small control city, making it less reliable than the FARS estimate, which passes pre-trends for total crashes. The city AM result may simply reflect noise in an underpowered, poorly identified specification.

We stress that these explanations are speculative, and the directional conflict remains an important unresolved puzzle. The safest interpretation is that the spring-forward transition increases fatal morning crashes (FARS) but may not increase—and could even decrease—the total count of morning crashes (city-level), perhaps through offsetting behavioral responses.

The FARS total-crash null is confirmed nationally ( $p = 0.954$ ), and the morning fatality increase (+26%, $p = 0.007$ ; Bonferroni-adjusted $p = 0.026$ ) is consistent with the core mechanism posited by prior literature: acute sleep deprivation from the spring-forward transition impairs driving performance during the early morning hours when circadian misalignment is most severe (Coren, 1996; Barnes and Wagner, 2009). This morning effect is consistent with sleep science research showing that even modest sleep loss (one hour) produces measurable impairments in reaction time, attention, and decision-making, with effects concentrated in the first hours after waking (Dinges et al., 1997). However, given the city–FARS AM conflict, we caution against strong claims about a universal morning crash increase; the effect may be specific to fatal crashes.

The FARS AM finding is supported by the robustness evidence in Section 7.1. Specifically: (1) the AM-specific pretrend test passes ( $F = 0.90$ , $p = 0.559$ ), consistent with the parallel trends assumption for the morning outcome; (2) the effect is significant at every bandwidth from 7 to 21 days, with effect sizes declining monotonically from +35% to +17% (exploratory bandwidth patterns)—the opposite of seasonal confounding; (3) the AM finding survives Bonferroni and Holm–Bonferroni multiplicity corrections at the 5% level (adjusted $p = 0.026$ ); (4) the result is robust to dropping either non-DST control state (AZ-only: +37%, p < 0.001; HI-only: +14%, p = 0.001); and (5) three of four AM placebo date tests are null, with only the +14-day shift (which overlaps with the real transition month) showing significance. Taken together, this body of evidence provides supportive evidence for the morning fatality finding beyond what a single DiD coefficient would support.

The fall-back results further illuminate the role of confounding. Without controls, the fall-back transition appears to reduce fatal crashes by 4.9% (p = 0.0003)—an effect that would be interpreted as “gaining an hour of sleep reduces crashes.” With the AZ/HI control, this effect vanishes entirely (p = 0.834), revealing it as a seasonal artifact.

Table 9 compares our estimates with the prior literature.

## 8.3. Limitations

We acknowledge several important limitations.

1. Single control city. Our DiD relies on a single control city (Tempe, AZ), which is substantially smaller (12.8 crashes/day) than the treatment cities (28–450 crashes/day). Tempe also differs from the treatment cities in climate, demographics, and urban form. While these level differences are absorbed by city fixed effects, differences in crash trends could violate the parallel trends assumption. Our pre-trend test indeed rejects parallel trends (F = 3.29, p = 0.0004), and our placebo tests show significant effects at non-DST dates. A stronger test would use multiple non-DST cities or a synthetic control method, but Tempe is the only sizable non-DST city with publicly available daily crash data.

2. Pre-trend failure. Despite the inclusion of a control group, pre-trend tests reject the parallel trends assumption. This means our DiD estimates should be interpreted with some caution, though the consistently null point estimates across many specifications provide reassurance.

3. Cannot rule out small effects. Our null finding does not prove that DST has zero effect on crashes. The 95% confidence interval for the main DiD estimate ( $-0.30 \pm 2 \times 2.84$ ) includes effects up to approximately $\pm 5.4$ crashes per day. With 7,635 observations, clustered standard errors of approximately 2.84, and $\alpha = 0.05$ , the minimum detectable effect at 80% power is approximately $\pm 5.6$ crashes per day, or roughly $\pm 4\%$ relative to the mean. This implies that our city-level analysis can rule out effects larger than 4% but lacks power to detect smaller effects. However, the precision of the null (p = 0.916) and its robustness across specifications makes a large effect implausible.

4. City-level crash data. Police-reported crash data may differ in reporting completeness across cities, and reporting thresholds may vary over time. We mitigate this concern through city fixed effects and city×year fixed effects in the no-control specification.

5. Crash counts, not rates. Our estimates capture changes in crash counts rather than crash rates per unit of traffic exposure. If DST transitions alter driving volume or timing, this could affect crash counts even absent a change in per-trip crash probability. Without traffic volume data, we cannot distinguish these channels.

Table 9

<table><tr><td>Study</td><td>Data</td><td>Outcome type</td><td>Method</td><td>Effect</td><td>Control group</td></tr><tr><td colspan="6">Panel A: Total crash outcomes</td></tr><tr><td>Coren (1996)</td><td>Canada</td><td>All crashes</td><td>Pre-post</td><td>+8%*</td><td>None</td></tr><tr><td>Robb and Barnes (2018)</td><td>New Zealand</td><td>Insurance claims</td><td>Pre-post</td><td>+16%*</td><td>None</td></tr><tr><td>Molina et al. (2022)</td><td>Florida</td><td>All crashes</td><td>Pre-post</td><td>+2-4%*</td><td>None</td></tr><tr><td>Fritz et al. (2020)</td><td>Meta-analysis</td><td>Mixed</td><td>Pooled OR</td><td>+6%*</td><td>Mixed</td></tr><tr><td>This paper (no ctrl)</td><td>3 U.S. cities</td><td>All crashes</td><td>Event study</td><td>+2.9%*</td><td>None</td></tr><tr><td>This paper (city DiD)</td><td>7 U.S. cities</td><td>All crashes</td><td>DiD</td><td>-0.2%</td><td>Tempe, AZ</td></tr><tr><td>This paper (FARS)</td><td>51 U.S. states</td><td>Fatal crashes</td><td>DiD</td><td>+0.2%</td><td>AZ + HI</td></tr><tr><td colspan="6">Panel B: Fatal / severity-specific / time-of-day outcomes</td></tr><tr><td>Varughese and Allen (2001)</td><td>U.S. (FARS)</td><td>Fatal crashes</td><td>Pre-post</td><td>+sig.</td><td>None</td></tr><tr><td>Smith (2016)</td><td>U.S. (FARS)</td><td>Fatal crashes</td><td>DiD (2007 change)</td><td>+5-7%*</td><td>Temporal</td></tr><tr><td>Laliotis and Sakellariou (2023)</td><td>Europe</td><td>Fatal crashes</td><td>DiD</td><td>+sig.</td><td>Temporal</td></tr><tr><td>Sherlock et al. (2022)</td><td>Great Britain</td><td>Road casualties</td><td>RDD</td><td>+sig.</td><td>Temporal</td></tr><tr><td>This paper (FARS AM)</td><td>51 U.S. states</td><td>Fatal, 6-10 AM</td><td>DiD</td><td>+26%*</td><td>AZ + HI</td></tr><tr><td>This paper (city AM)</td><td>7 U.S. cities</td><td>All crashes, 6-10 AM</td><td>DiD</td><td>-5.0%†</td><td>Tempe, AZ</td></tr></table>

Notes: $^{*}$ denotes p < 0.05; $\dagger$ denotes p < 0.10. Effect sizes are approximate and not directly comparable across studies due to differences in outcome definitions, populations, and methods. a Smith (2016) uses the 2007 DST extension as a natural experiment, with pre-2007 weeks serving as temporal controls—a different identification strategy from geographic DiD. b City-level DiD pre-trend tests fail; estimates are illustrative. Blue rows = this paper; green row = key AM finding.

6. External validity. Our sample covers seven U.S. cities and may not generalize to other countries, rural areas, or settings where the DST transition has different effects on sleep or driving patterns.

## 8.4. Implications for DST Policy

The DST policy debate has been active on both sides of the Atlantic. The European Commission proposed Directive 2018/0332 to end seasonal clock changes, citing health and safety evidence including traffic crashes (European Commission, 2018). In the United States, the Sunshine Protection Act would make DST permanent year-round. The American Academy of Sleep Medicine has recommended eliminating DST transitions (Rishi et al., 2020).

Our findings suggest that the traffic safety argument for abolishing DST is more nuanced than previously assumed. The widely reported total-crash increase is likely an artifact of seasonal confounding, and the safety benefits of eliminating DST transitions have been overstated in that dimension. However, the significant increase in morning fatal crash counts (+26%, p = 0.007; Bonferroni-adjusted p = 0.026) identified in the FARS data is statistically robust and potentially policy-relevant, surviving several robustness checks. The AM finding now rests on a particularly strong evidentiary foundation: AM-specific parallel trends are validated (F = 0.90, p = 0.559); the effect is consistent across all bandwidths; it survives both conservative multiplicity corrections and the exclusion of either control state; and placebo tests are mostly null. This morning effect is consistent with the broader literature on sleep deprivation and driving impairment (Coren, 1996; Barnes and Wagner, 2009) and suggests that targeted interventions—such as delayed school and work start times in the week following spring-forward, or public awareness campaigns about morning drowsy driving—may be more effective than abolishing DST altogether.

The distinction between total and time-specific effects has important implications for the DST policy debate. Proponents of eliminating DST transitions have cited total-crash increases of 5–7% as a key argument (Smith, 2016; Rishi et al., 2020). Our evidence suggests that this aggregate figure is inflated by seasonal confounding, but that the robust increase in morning fatal crash counts is statistically robust and consistent with but does not prove the sleep deprivation hypothesis. Policymakers should weigh this more targeted evidence rather than relying on overstated aggregate claims. In particular, the acute morning effect documented here—rising to +35% in the narrowest bandwidth capturing the days immediately after spring-forward—points to a concentrated window of elevated crash frequency where behavioral and scheduling interventions could have meaningful safety impact.

## 9. Conclusion

This paper revisits the DST–crash relationship using a difference-in-differences design with non-DST control groups, combining city-level police-reported crash data with national fatal crash data from FARS. Three findings emerge. First, the widely cited total-crash effect vanishes with proper controls, suggesting that prior estimates conflated seasonal trends with the DST transition. Second, morning fatal crashes increase significantly after spring-forward, an effect that survives multiplicity correction, multiple bandwidths, and control-state exclusions. Third, the comparison between specifications with and without controls reveals substantial seasonal confounding, as fall-back effects that appear highly significant without controls become precisely null once non-DST states are included.

These findings carry two policy implications. The aggregate traffic safety argument for abolishing DST is weaker than previously assumed, but the acute morning fatality increase—concentrated in the days immediately following spring-forward—warrants targeted interventions such as delayed school and work start times or morning drowsy-driving awareness campaigns during the post-transition week.

Several limitations merit attention. The city-level analysis relies on a single small control city and fails pre-trend tests, limiting its causal credibility. The morning fatality finding, while robust across FARS specifications, was not pre-registered and conflicts with the city-level AM result, which moves in the opposite direction. We lack traffic volume data to distinguish crash count from crash rate effects. Future research should incorporate exposure-based denominators, extend the analysis to non-fatal injury crashes, and explore whether the severity-specific pattern documented here generalizes across settings.

## CRediT authorship contribution statement

Anonymous: Conceptualization, Methodology, Data curation, Formal analysis, Writing – original draft.

## Declaration of competing interest

The authors declare no competing interests.

## Data availability

City-level crash data are publicly available from NYC OpenData, Chicago Data Portal, LAPD OpenData, Seattle GeoData, Boston OpenData, Denver Open Data, and Tempe OpenData. National fatal crash data are from NHTSA's Fatality Analysis Reporting System (FARS). Analysis code is available upon request.

## References

Arizona State Legislature, 1968. Arizona revised statutes § 1-242: Standard time. Arizona exempted from DST under the Uniform Time Act of 1966, effective 1968.

Ashenfelter, O., Greenstone, M., 2004. Using mandated speed limits to measure the value of a statistical life. Journal of Political Economy 112, S226–S267. doi:10.1086/379932.

Barnes, C.M., Wagner, D.T., 2009. Changing to daylight saving time cuts into sleep and increases workplace injuries. Journal of Applied Psychology 94, 1305–1317. doi:10.1037/a0015320.

Carey, R.N., Sarma, K.M., 2017. Impact of daylight saving time on road traffic collision risk: a systematic review. BMJ Open 7, e014319. doi:10.1136/bmjopen-2016-014319.

Coate, D., Markowitz, S., 2004. The effects of daylight and daylight saving time on US pedestrian fatalities and motor vehicle occupant fatalities. Accident Analysis & Prevention 36, 351–357. doi:10.1016/S0001-4575(03)00015-0.

Coren, S., 1996. Daylight savings time and traffic accidents. New England Journal of Medicine 334, 924–925. doi:10.1056/NEJM199604043341416.

DeAngelo, G., Hansen, B., 2014. Life and death in the fast lane: Police enforcement and traffic fatalities. American Economic Journal: Economic Policy 6, 231–257. doi:10.1257/pol.6.2.231.

Dinges, D.F., Pack, F., Williams, K., Gillen, K.A., Powell, J.W., Ott, G.E., Aptowicz, C., Pack, A.I., 1997. Cumulative sleepiness, mood disturbance, and psychomotor vigilance performance decrements during a week of sleep restricted to 4–5 hours per night. Sleep 20, 267–277. doi:10.1093/sleep/20.4.267.

European Commission, 2018. Proposal for a directive of the European Parliament and of the council discontinuing seasonal changes of time and repealing Directive 2000/84/EC. Brussels. COM(2018) 639 final.

Fisher, R.A., 1935. The Design of Experiments. Oliver & Boyd, Edinburgh.

Fritz, J., VoPham, T., Wright, K.P., Vetter, C., 2020. A chronobiological evaluation of the acute effects of daylight saving time on traffic accident risk. Current Biology 30, 729–735. doi:10.1016/j.cub.2019.12.045.

Gelman, A., Stern, H., 2006. The difference between “significant” and “not significant” is not itself statistically significant. The American Statistician 60, 328–331. doi:10.1198/000313006X152649.

Goodman-Bacon, A., 2021. Difference-in-differences with variation in treatment timing. Econometrica 89, 2381–2423. doi:10.3982/ECTA16410.

Hausman, C., Rapson, D.S., 2018. Regression discontinuity in time: Considerations for empirical applications. Annual Review of Resource Economics 10, 533–552. doi:10.1146/annurev-resource-121517-033306.

Hicks, R.A., Lindseth, K., Hawkins, J., 1983. Daylight saving-time changes increase traffic accidents. Perceptual and Motor Skills 56, 64–66. doi:10.2466/PMS.1983.56.1.64.

Janszky, I., Ljung, R., 2008. Shifts to and from daylight saving time and incidence of myocardial infarction. New England Journal of Medicine 359, 1966–1968. doi:10.1056/NEJMc0807104.

Lahti, T., Sysi-Aho, J., Haukka, J., Partonen, T., 2010. Daylight saving time transitions and road traffic accidents. Journal of Environmental and Public Health 2010, 657167. doi:10.1155/2010/657167.

Laliotis, I., Sakellariou, C., 2023. Summertime and the drivin' is easy? Daylight saving time and vehicle accidents. Health Economics 32, 1495–1516. doi:10.1002/hec.4673.

Li, H., Graham, D.J., 2016. Quantifying the causal effects of 20 mph zones on road casualties in London via doubly robust estimation. Accident Analysis & Prevention 93, 160–168. doi:10.1016/j.aap.2016.04.020.

Molina, J.E., Al-Deek, H., Ishak, S., 2022. Relationship between daylight saving time and traffic crashes in Florida. Transportation Research Record 2676, 567–579. doi:10.1177/03611981221108396.

National Highway Traffic Safety Administration, 2022. Traffic Safety Facts Annual Report 2022. Technical Report. U.S. Department of Transportation. Washington, DC.

Prats-Uribe, A., Tobias, A., Prieto-Alhambra, D., 2018. Excess risk of fatal road traffic accidents on the day of daylight saving time change. Epidemiology 29, e44–e45. doi:10.1097/EDE.0000000000000865.

Rishi, M.A., Ahmed, O., Barratt, J.H., Dahiya, S., Durmer, J.S., Kapur, V.K., Kotagal, S., Kunisaki, K.M., Kushida, C.A., Maganti, R.K., Maski, K., Ramar, K., Redline, S., Rowley, J.A., Shelgikar, A.V., Trotti, L.M., 2020. Daylight saving time: An American Academy of Sleep Medicine position statement. Journal of Clinical Sleep Medicine 16, 1781–1784. doi:10.5664/jcsm.8780.

Robb, D., Barnes, T., 2018. Accident rates and the impact of daylight saving time transitions. Accident Analysis & Prevention 111, 193–201. doi:10.1016/j.aap.2017.11.029.

Roth, J., Sant'Anna, P.H.C., Bilinski, A., Poe, J., 2023. What's trending in difference-in-differences? A synthesis of the recent econometrics literature. Journal of Econometrics 235, 2218–2244. doi:10.1016/j.jeconom.2023.03.008.

Sherlock, J., Sherlock, O., Carey, D., 2022. Road traffic casualties in Great Britain at daylight savings time transitions: a causal regression discontinuity design analysis. BMJ Open 12, e054193. doi:10.1136/bmjopen-2021-054193.

Smith, A.C., 2016. Spring forward at your own risk: Daylight saving time and fatal vehicle crashes. American Economic Journal: Applied Economics 8, 65–91. doi:10.1257/app.20140100.

Varughese, J., Allen, R.P., 2001. Fatal accidents following changes in daylight savings time: the American experience. Sleep Medicine 2, 31–36. doi:10.1016/S1389-9457(00)00032-0.

Woods, A.N., Farmer, C.M., Tefft, B.C., 2025. Daylight saving time and fatal crashes: The impact of changing light conditions. Journal of Safety Research 92, 350–358. doi:10.1016/j.jsr.2025.02.010.

World Health Organization, 2018. Global Status Report on Road Safety 2018. Technical Report. World Health Organization. Geneva.

Zhai, J., Huang, H., Chen, H., Li, Y., 2022. Assessing the safety effectiveness of citywide speed limit reduction: A causal inference approach integrating propensity score matching and spatial difference-in-differences. Transportation Research Part A: Policy and Practice 157, 222–236. doi:10.1016/j.tra.2022.01.012.