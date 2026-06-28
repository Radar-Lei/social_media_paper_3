# AAAP-D-26-00952 审稿意见汇总

**稿件标题**：Does Daylight Saving Time Increase Traffic Crashes? Seasonal Confounding and a Morning Fatality Effect

**稿件编号**：AAAP-D-26-00952

**期刊**：Accident Analysis and Prevention (AAP)

**整理日期**：2026-06-28

**意见来源**：
1. `AAAP-D-26-00952-reviews.pdf`（编辑汇总的两位审稿人综合意见）
2. `Initial submission/Reviewer 1/AAAP-D-26-00952 with comments.pdf`（Reviewer 1 在原文上做的 48 条 PDF 批注）

---

## 目录

- [一、Reviewer 1 — 综合意见](#一reviewer-1--综合意见)
- [二、Reviewer 2 — 综合意见](#二reviewer-2--综合意见)
- [三、Reviewer 1 — 原文批注（共 48 条，按页码/章节排序）](#三reviewer-1--原文批注共-48-条按页码章节排序)
  - [批注主题分类索引](#批注主题分类索引)
  - [Page 3 — Introduction 开篇](#page-3--introduction-开篇)
  - [Page 4 — Introduction 中部](#page-4--introduction-中部)
  - [Page 5 — Literature Review / Figure 1](#page-5--literature-review--figure-1)
  - [Page 6 — Data 章节](#page-6--data-章节)
  - [Page 7 — Empirical Strategy](#page-7--empirical-strategy)
  - [Page 8 — Empirical Strategy 末尾 + Results](#page-8--empirical-strategy-末尾--results)
  - [Page 9 — Results / Figure（DST Cities vs. Tempe Control）](#page-9--results--figuredst-cities-vs-tempe-control)
  - [Page 10 — Bandwidth Sensitivity / Summer Placebo](#page-10--bandwidth-sensitivity--summer-placebo)
  - [Page 11 — 进入 Primary Analysis (FARS)](#page-11--进入-primary-analysis-fars)
  - [Page 12 — Figure: Raw crash counts](#page-12--figure-raw-crash-counts)
  - [Page 13 — AM-Specific Robustness](#page-13--am-specific-robustness)
  - [Page 14 — Discussion: Reconciling with Prior Literature](#page-14--discussion-reconciling-with-prior-literature)
  - [Page 15 — Discussion / Limitations](#page-15--discussion--limitations)
  - [Page 16 — Table: Literature Comparison](#page-16--table-literature-comparison)
- [四、共性问题总结（用于起草 Response Letter）](#四共性问题总结用于起草-response-letter)

---

## 一、Reviewer 1 — 综合意见

**审稿人**：Reviewer 1
**审稿日期**：08/06/2026（初稿）
**总体评价**：**论文写得非常好**（very well written），论点清晰——以往关于 DST 初期交通死亡增加的结论因季节性混杂而被夸大。检测非常全面（very comprehensive）。

> Reviewer 1 在正文 PDF 中提供了**大量批注**（共 48 条，详见第三节），综合意见中列出了主要关切：

### R1-汇总-1：必须澄清 bandwidth（时间窗口），并避免不同带宽研究间的直接比较

- DST 影响随时间衰减是预期内的，但论文在很多结果处**未注明带宽**就给出结论。
- **Table 9（文献对比表）必须报告每篇研究的带宽**——这是一张很有用的表。
- 该表还应说明**季节性是否被纳入**（例如有些研究使用月度指数 / monthly indices）。

### R1-汇总-2：建模局限较严重，必须补充交通量数据（traffic volume）

- 论文已承认局限，但部分局限其实**相当严重**——尤其是：
  - 非 DST 对照城市 Tempe 数据量太少；
  - 未考虑 DST 时段前后**交通量本身的季节性变化**。
- 作者应当（且大概率不难）**给出 7 个城市（甚至州级）的交通量数据**。

### R1-汇总-3：第一个局限可以用一个"加性模型"完全解决——加入季节性与星期效应

- Reviewer 1 建议：在模型中**显式加入 seasonality + day-of-week**（以及两者的交互）。
- 引用的若干文献本身就考虑了季节性，本文应当跟进。
- 这样做不仅能解决识别问题，**很可能反而强化本文的结论**。

### R1-汇总-4：必须区分"primary study（FARS）"与"illustrative study（city-level）"

- 目前主分析（FARS）仅占 3 页，而 city-level 占了 5 页，篇幅倒挂。
- **建议：将 city-level 分析（Sections 3–6）整体移入 Appendix**，让读者注意力集中到主分析上。

---

## 二、Reviewer 2 — 综合意见

**审稿人**：Reviewer 2
**审稿日期**：10/06/2026（初稿）
**总体评价**：肯定论文使用地理 DiD、以非 DST 管辖区作为反事实、跳出传统 pre-post 框架；认可"以往报告的总事故上升主要是季节性混杂产物"以及"spring-forward 后早 6–10am 致命事故 +26%"这一稳健结论。

> Reviewer 2 提出 **4 条关键批评**：

### R2-1：使用绝对日计数而非真实"事故率"（缺乏交通量归一化）

- 经验模型完全基于**绝对日事故计数**，而非按交通量（如 VMT/Vehicle Miles Traveled）归一化的事故率。
- 由于缺乏**高频交通量数据**，无法分辨：观察到的早高峰上升究竟是**驾驶员生理损伤**，还是**早高峰通勤密度本身的迁移**。

### R2-2：核心因果证据完全来自 FARS —— 存在"严重性陷阱（severity trap）"

- 主要、经过验证的因果证据全部来自 FARS，而 FARS **只覆盖至少有一人死亡的事故**。
- 这意味着模型实际测量的是**急性睡眠剥夺下事故致死率的升级**，而不是**驾驶员失误或事故频次的普遍变化**。
- 推广到"所有事故"的范围受限。

### R2-3：城市面板的对照城市 Tempe 太小，平行趋势失败、夏季安慰剂出现假阳性

- 城市面板使用**单一、低事故量**对照城市 Tempe, AZ。
- 平行趋势检验**显著失败**（F=3.29, p=0.0004）。
- 任意选择的**夏季安慰剂窗口**也出现**假阳性**，证明 Tempe **未能正确镜像**巨型处理城市的季节轨迹。

### R2-4：日度面板忽略了"时间长度扭曲（timeline warp）"——DST 当日的物理小时数不同

- 作者把事故按标准日面板（±14 天窗口）汇总，但忽略了关键的**时间长度扭曲**。
- 在美国，凌晨 2 点的拨钟意味着：
  - **Spring-Forward Sunday 物理上只有 23 小时**；
  - **Fall-Back Sunday 物理上则有 25 小时**。
- 把这些**不规则时长**直接丢进日计数模型，会在 Day 0 引入**机械性的测量误差**。

---

## 三、Reviewer 1 — 原文批注（共 48 条，按页码/章节排序）

> 每条批注包含：①在原文 PDF 中的位置（页码 + 章节 + 行号/图表号）；②Reviewer 高亮的原文片段；③Reviewer 的具体意见；④（可选）对应到 LaTeX 源文件 `paper/main.tex` 或 `paper/fig_framework.tex` 的精确位置。

### 批注主题分类索引

为了便于起草 Response Letter，把 48 条批注按主题归并：

| 主题簇 | 涉及批注编号 | 核心诉求 |
|---|---|---|
| **A. 时间窗口 / bandwidth 必须明示** | #1, #3, #5, #6, #9, #10, #26, #36, #42, #48 | 所有百分比/系数都要标注时间长度（4 小时 / 1 天 / 1 周） |
| **B. 季节性 + 星期效应显式建模** | #2, #13, #38 | 在 DiD 中加入 seasonality、day-of-week 及其交互 |
| **C. 交通量数据（crash rate 而非 count）** | #18, #19, #20, #47 | 必须补充 7 城市或州级 VMT/traffic volume |
| **D. 6–10 AM 结果在 city-level 缺失** | #14, #17, #19, #20, #23, #28 | 解释为何 7 城市只到日级，无法对 AM slot 做对照 |
| **E. City–FARS AM 方向矛盾** | #7, #8, #31, #40 | 解释 -5% (city) vs +26% (FARS) 的差异 |
| **F. 结构调整：city-level 移入 Appendix** | #21, #25, #34 | 区分 illustrative vs primary，重排章节 |
| **G. 更细的时间分组（hourly / 10–1, 1–4 等）** | #29, #37, #32 | 报告 10am–1pm、1–4pm；±1 天带宽 |
| **H. 文献对照表须含带宽** | #48, #11, #42 | Table 9/lit comp 加入 bandwidth 列 |
| **I. 其他细节建议（正面）** | #12, #22, #27, #30, #33, #41, #43, #44, #45, #46 | 评论中肯，多数为"再加细节"或"good point" |

---

### Page 3 — Introduction 开篇

#### 批注 #1（Page 3）

- **章节位置**：§1 Introduction，第 1 段（描述 Smith 2016 等的"5–7% increase"）
- **LaTeX 位置**：`main.tex` L74
- **高亮原文**：
  > "...Smith2016 estimated a **5–7% increase** in fatal motor vehicle crashes following the spring transition..."
- **Reviewer 意见**：
  > "must note the period — 4 hours, 1 day, 1 week?"
- **主题**：A（带宽明示）

---

#### 批注 #2（Page 3）

- **章节位置**：§1 Introduction，第 3 段（论述"no control group → 无法识别"）
- **LaTeX 位置**：`main.tex` L78
- **高亮原文**：
  > "...Without a control group..., **it is impossible to distinguish** a genuine DST effect from the normal seasonal trajectory of crash counts."
- **Reviewer 意见**：
  > "not true. One can have a model taking seasonality into account."
- **主题**：B（季节性显式建模）

---

### Page 4 — Introduction 中部

#### 批注 #3（Page 4）

- **章节位置**：§1 Introduction，第 5 段（描述 replication 的 +7.8/day）
- **LaTeX 位置**：`main.tex` L82
- **高亮原文**：
  > "...we recover the familiar result: **+7.8 crashes per day** (+2.9%, p = 0.002)..."
- **Reviewer 意见**：
  > "for how long? Just the Sunday of DST beginning?"
- **主题**：A

---

#### 批注 #4（Page 4）

- **章节位置**：§1 Introduction，第 6 段（FARS 数据描述）
- **LaTeX 位置**：`main.tex` L84
- **高亮原文**：
  > "...375,658 fatal crashes across **all 51 states**..."
- **Reviewer 意见**：
  > "Do you mean all 50 states and DC?"
- **主题**：表述澄清（50 + DC = 51，需要明示）

---

#### 批注 #5（Page 4）

- **章节位置**：§1 Introduction，第 6 段（FARS 总事故 null + pre-trend 通过）
- **LaTeX 位置**：`main.tex` L84–85
- **高亮原文**：
  > "...serving as non-DST controls. The FARS analysis confirms the total-crash null (p = 0.954) and—critically—passes the pre-trend test for total crashes (F = 0.73, p = 0.725), unlike the city-level analysis."
- **Reviewer 意见**：
  > "Again, no reference is made to the time period you are considering. Is it just the day DST begins, or the week? what period?"
- **主题**：A

---

#### 批注 #6（Page 4）

- **章节位置**：§1 Introduction，第 6 段（晨间效应与睡眠剥夺机制一致）
- **LaTeX 位置**：`main.tex` L84
- **高亮原文**：
  > "...specific finding. **This morning effect is consistent with the sleep-deprivation mechanism** emphasized in prior literature (Coren, 1996; Barnes and Wagner, 2009) and suggests that..."
- **Reviewer 意见**：
  > "If you're only considering one day as the unit of analysis, then it would be removing must of the effect of over-sleeping and rushing to work (Sunday being a non-work day for most people)"
- **主题**：A + 机制讨论（周日非工作日 → 通勤/睡过头机制被削弱）

---

#### 批注 #7（Page 4）

- **章节位置**：§1 Introduction，第 6 段（city-level AM 结果方向相反）
- **LaTeX 位置**：`main.tex` L84
- **高亮原文**：
  > "...Notably, the **city-level AM result** goes in the opposite direction (−5.0%, p = 0.059)..."
- **Reviewer 意见**：
  > "meaning the 7 cities have quite a different result to the 50 states + DC? Would be good to at least hint at the potential explanation for this here"
- **主题**：E（city–FARS AM 矛盾）

---

#### 批注 #8（Page 4）

- **章节位置**：§1 Introduction，第 7 段（"robust increase in morning fatal crash counts"）
- **LaTeX 位置**：`main.tex` L86
- **高亮原文**：
  > "...but the **robust increase in morning fatal crash counts** from spring-forward sleep loss is statistically robust and potentially policy-relevant."
- **Reviewer 意见**：
  > "how is it robust if the reverse is true for you 7 cities?"
- **主题**：E

---

#### 批注 #9（Page 4）

- **章节位置**：§1 Introduction，第 8 段（三大贡献之二）
- **LaTeX 位置**：`main.tex` L88
- **高亮原文**：
  > "...we introduce a non-DST control group..., addressing the fundamental **identification challenge that has limited prior work**. Second, we demonstrate that the widely cited **total-crash effect (5–7%) disappears with proper controls**, revealing seasonal confounding as a..."
- **Reviewer 意见**：
  > "Is this is over a week, it's quite understandable. Over a day, I would question it, especially when you see such a strong results for the 4 hours of that first day (Sunday). Why not discuss time frame?"
- **主题**：A

---

#### 批注 #10（Page 4）

- **章节位置**：§2.1 Literature Review — DST and Traffic Safety（Smith 2016 段落）
- **LaTeX 位置**：`main.tex` L104
- **高亮原文**：
  > "...Smith estimated approximately 30 additional fatal crashes nationally **in the week** following the spring transition..."
- **Reviewer 意见**：
  > "this is the first time in the paper you state the time period for the increase."
- **主题**：A（批评：在论文中首次明示时间周期居然要等到第 2 节）

---

#### 批注 #11（Page 4）

- **章节位置**：§2.1 Literature Review（Robb 2018 段落）
- **LaTeX 位置**：`main.tex` L106
- **高亮原文**：
  > "...Robb (2018) analyzed 12.6 million accident claims in New Zealand and found a 16% increase **on the first day after the spring transition**..."
- **Reviewer 意见**：
  > "this result seems entirely consistent with your +26% over the first four hours. As the seasonal effect (which is what you're arguing is the issue that most studies aren't taking into account) will be less for 1 day than 7. And this paper has 12 seasonality indices (per year)."
- **主题**：H（带宽）+ 论证逻辑：1 天效应天然小于 7 天效应，可与本文 4 小时结果对照

---

### Page 5 — Literature Review / Figure 1

#### 批注 #12（Page 5）

- **章节位置**：§2.1 Literature Review 末段（publication bias）
- **LaTeX 位置**：`main.tex` L108
- **高亮原文**：
  > "...**The publication bias toward positive findings in this literature has not been formally assessed but is a concern given the strong prior belief that DST 'must' affect crash risk** through sleep deprivation."
- **Reviewer 意见**：
  > "Good point, but there are other potential explanations — oversleeping and rushing to work, etc."
- **主题**：I（补充机制讨论）

---

#### 批注 #13（Page 5）

- **章节位置**：§2.2 Identification Challenges in DST Research（"This design is vulnerable to seasonal confounding"）
- **LaTeX 位置**：`main.tex` L114
- **高亮原文**：
  > "**This design is vulnerable to seasonal confounding**."
- **Reviewer 意见**：
  > "But there are models which incorporate seasonality. Moreover incorporating non-DST cities as controls introduces the problem of differences in weather, location in time-zone, latitude (I note the seasonal impact would likely be higher for latitudes further from the equator, and that at a national level few countries near the equator have DST), etc. [I note that the first of these is controlled for in both of your analyses via NOAA data). These must be taken into account some how. These issues should be acknowledged"
- **主题**：B + 控制组异质性（天气、时区位置、纬度）

---

#### 批注 #14（Page 5）

- **章节位置**：Figure 1 — Research Framework（caption）
- **LaTeX 位置**：`fig_framework.tex` L195
- **高亮原文**：
  > "...**Both analyses converge on a null total effect, while FARS reveals a robust +26% increase in morning (AM 6–10) fatal crashes. Robustness checks include bandwidth sensitivity**..."
- **Reviewer 意见**：
  > "What is the equivalent value for the City-level data for 6–10am? Or is that data only available by day. You need to be more transparent about the data set. Would be very interesting to know what the figure for the 50+1 regions is for Monday 6–10am (where there will be more commuting). Could also indicate the duration of the effect."
- **主题**：D（city-level 6–10am 缺失）+ 建议：报告周一 6–10am 子组

---

#### 批注 #15（Page 5）

- **章节位置**：Figure 1 — Research Framework（FARS DiD 方法框 vs City DiD 方法框）
- **LaTeX 位置**：`fig_framework.tex` L112（City：City×year + DOW FE）vs L117（FARS：State + year + DOW FE）
- **高亮原文**：
  > "**State + year**"（FARS DiD method box）/ "City×year"（City DiD method box）
- **Reviewer 意见**：
  > "Any reason this DiD is State + year, whereas the City-Level data is City*year?"
- **主题**：方法论一致性（city-level 用 city×year FE，FARS 用 state + year FE，需说明原因）

---

### Page 6 — Data 章节

#### 批注 #16（Page 6）

- **章节位置**：§3.1 Study Area — Table 1（Study cities）注释
- **LaTeX 位置**：`main.tex` L160（Table 1 note）
- **高亮原文**：
  > "...Obs. refers to city-day observations in the analysis panel **(± 14 days around each DST transition, 2012–2025)**..."
- **Reviewer 意见**：
  > "This is a huge window where one would expect seasonal impacts to dominate"
- **主题**：A + bandwidth 选择（±14 天太宽）

---

#### 批注 #17（Page 6）

- **章节位置**：§3.2 Traffic Crash Data（"aggregate to city-day level"）
- **LaTeX 位置**：`main.tex` L169
- **高亮原文**：
  > "...We aggregate crashes to the city-day level for analysis **at the daily level**..."
- **Reviewer 意见**：
  > "OK, this now explains why you can't get an equivalent result for the 6–10am period"
- **主题**：D（确认了为何 city-level 无法复现 6–10am）

---

#### 批注 #18（Page 6）

- **章节位置**：§3.1 Study Area（"address this concern"）
- **LaTeX 位置**：`main.tex` L165
- **高亮原文**：
  > "...We **address this concern** through multiple robustness checks, including leave-one-out analyses and randomization inference..."
- **Reviewer 意见**：
  > "Question is whether this is sufficient. The crash rate is very low volume, suggesting it's very difficult to isolate effects"
- **主题**：C（Tempe 体量过小）

---

#### 批注 #19（Page 6）

- **章节位置**：§3.2 Traffic Crash Data（"time of day to the hour"）
- **LaTeX 位置**：`main.tex` L169
- **高亮原文**：
  > "...The **data include crash date and, for most cities, time of day (to the hour), enabling disaggregation into morning-commute** (AM: 6:00–9:59) and afternoon-commute (PM: 4:00–6:59) windows..."
- **Reviewer 意见**：
  > "now you say it's at hourly level. Need to be consistent here. If 6–10am slot is available, then why don't you report the 6–10am result for the 7-city data?"
- **主题**：D + 内部一致性（既说有小时级数据，为何不报告 6–10am？）

---

#### 批注 #20（Page 6）

- **章节位置**：§3.2 Traffic Crash Data（数据汇总到 city-day）
- **LaTeX 位置**：`main.tex` L169
- **高亮原文**：
  > "...2025, with coverage varying by city. **We aggregate crashes to the city-day level for analysis.**"
- **Reviewer 意见**：
  > "Presumably you do this due to the sparsity of the data for Tempe. But you've lost the ability to establish robustness for comparing the 6–10am slot in this analysis. This needs to be acknowledged"
- **主题**：D（建议显式承认因 Tempe 稀疏而放弃 AM slot）

---

#### 批注 #21（Page 6）

- **章节位置**：§3 Data（章节标题）
- **LaTeX 位置**：`main.tex` L130
- **高亮原文**：
  > "**3. Data**"
- **Reviewer 意见**：
  > "Should be clearer that this section is not your primary analysis (the 50+1 states on the FARS data)"
- **主题**：F（章节定位不清）

---

### Page 7 — Empirical Strategy

#### 批注 #22（Page 7）

- **章节位置**：§4.4 Additional Specifications（triple-difference with weekday）
- **LaTeX 位置**：`main.tex` L253
- **高亮原文**：
  > "...a triple-difference specification that interacts the DiD with a weekday indicator, **testing whether the DST effect differs between weekdays (when commute-related exposure is highest) and weekends**..."
- **Reviewer 意见**：
  > "Good idea, although some papers should that this is pronounced within week-day effect on motor vehicle accident rates (increasing from Monday to Friday)"
- **主题**：I（建议引用"周一到周五递增"的文献）

---

#### 批注 #23（Page 7）

- **章节位置**：§4.6 Multiple Comparisons and Pre-Specification
- **LaTeX 位置**：`main.tex` L262
- **高亮原文**：
  > "**We examine three outcome families (total, AM, PM crashes) across two transition types (spring-forward, fall-**..."
- **Reviewer 意见**：
  > "But in 3.2 you state that you aggregate to the day level? Here you are splitting again (to AM and PM?)"
- **主题**：D + 内部一致性矛盾

---

#### 批注 #24（Page 7）

- **章节位置**：§4.6 Multiple Comparisons and Pre-Specification（AM 是 exploratory）
- **LaTeX 位置**：`main.tex` L262
- **高亮原文**：
  > "...**PM, fall total). We did not pre-register the AM outcome as our primary hypothesis; our initial focus was on total crashes. The AM finding emerged from exploratory time-**..."
- **Reviewer 意见**：
  > "Again, explain why — likely due to the lack of data in Tempe?"
- **主题**：D + 推测 AM 没预设是因为 Tempe 数据不足

---

### Page 8 — Empirical Strategy 末尾 + Results

#### 批注 #25（Page 8）

- **章节位置**：Table 4 — Research design summary（caption）
- **LaTeX 位置**：`main.tex` L270（Table caption）
- **高亮原文**：
  > "**Research design summary**"
- **Reviewer 意见**：
  > "To aid the reader it might be worth noting here that this is for the City-level study, not the FARS one (Section 7). While the latter study is the 'primary' analysis, the relative volume of material in this study is quite high"
- **主题**：F（再次提示 city-level vs FARS 篇幅失衡）

---

#### 批注 #26（Page 8）

- **章节位置**：§5.1 Replicating Prior Findings（+7.83 crashes/day）
- **LaTeX 位置**：`main.tex` L304
- **高亮原文**：
  > "...the spring-forward transition is associated with **+7.83 additional crashes per day** (+2.9%, p = 0.002)..."
- **Reviewer 意见**：
  > "For how many days?"
- **主题**：A

---

#### 批注 #27（Page 8）

- **章节位置**：§5.2 City-Level DiD（"motivating evidence"）
- **LaTeX 位置**：`main.tex` L312
- **高亮原文**：
  > "**We reiterate that these city-level results should be interpreted as motivating evidence for the FARS analysis rather than as standalone causal estimates, given the pre-trend**..."
- **Reviewer 意见**：
  > "Good point to make"
- **主题**：I（正面认可）

---

#### 批注 #28（Page 8）

- **章节位置**：§5.3 Time-of-Day Heterogeneity
- **LaTeX 位置**：`main.tex` L355
- **高亮原文**：
  > "**Disaggregating by time of day reveals a nuanced pattern. In the DiD specification, AM crashes (6:00–9:59) show a marginally significant decrease of −1.30 per day (−5.0%, p = 0.059), while PM cras**..."
- **Reviewer 意见**：
  > "again, I don't understand how you can provide AM data when you state (p.4) you've aggregated to the level of day"
- **主题**：D（与 §3.2 的"日级聚合"自相矛盾）

---

#### 批注 #29（Page 8）

- **章节位置**：§5.3 Time-of-Day Heterogeneity（mechanical redistribution 解释）
- **LaTeX 位置**：`main.tex` L355
- **高亮原文**：
  > "...opposite direction to what the **sleep-deprivation hypothesis would predict and may reflect a mechanical redistribution of traffic timing due to the clock shift rather than a change in crash frequency per trip**..."
- **Reviewer 意见**：
  > "explain how one could test this, e.g., with hourly data, rather than 4-hour periods"
- **主题**：G（建议小时级检验）

---

#### 批注 #30（Page 8）

- **章节位置**：§5.4 Event Study Evidence（"city-specific seasonal patterns"）
- **LaTeX 位置**：`main.tex` L363
- **高亮原文**：
  > "...**This could reflect city-specific seasonal patterns (e.g., different timing of spring weather onset across latitudes) or noise from the small control group. We note, however,**..."
- **Reviewer 意见**：
  > "good point"
- **主题**：I（正面认可）

---

### Page 9 — Results / Figure（DST Cities vs. Tempe Control）

#### 批注 #31（Page 9）

- **章节位置**：Results 部分图表（图例标题 "DST Cities vs. Tempe Control"——位于 raw data 或 event study 类图内）
- **LaTeX 位置**：推测在 `figures/fig1_raw_data.pdf` 或 `fig2_event_study.pdf` 中（图例文本）
- **高亮原文**：
  > "**DST Cities vs. Tempe Control**"
- **Reviewer 意见**：
  > "How do you explain the approx 25% reduction for the full day 0, and the 26% increase in the FARS data for the first 4 hours of that day 0? Seems a remarkable difference"
- **主题**：E（city −25% 全日 vs FARS +26% 早 4 小时——惊人差异需解释）

---

### Page 10 — Bandwidth Sensitivity / Summer Placebo

#### 批注 #32（Page 10）

- **章节位置**：§6.2 Bandwidth Sensitivity — Table 5（±7 days 行）
- **LaTeX 位置**：`main.tex` L432（Table 5 第一数据行）
- **高亮原文**：
  > "**±7 days +2.5 0.648 +4.51∗ 0.081**"
- **Reviewer 意见**：
  > "Why not do a +/- 1 day?"
- **主题**：G（更窄带宽：±1 天）

---

#### 批注 #33（Page 10）

- **章节位置**：§6.6 Summer Placebo Tests（"serious concern"）
- **LaTeX 位置**：`main.tex` L476
- **高亮原文**：
  > "**These results are a serious concern** for the city-level DiD specification."
- **Reviewer 意见**：
  > "Good you report this"
- **主题**：I（肯定坦诚报告）

---

### Page 11 — 进入 Primary Analysis (FARS)

#### 批注 #34（Page 11）

- **章节位置**：§6 Robustness 末尾 / §7 Primary Analysis 之前（"as illustrative"）
- **LaTeX 位置**：`main.tex` L310/L312（"illustrative"措辞）— 出现在 §6 末段或 §7 章首附近
- **高亮原文**：
  > "**as illustrative**"
- **Reviewer 意见**：
  > "Given this, and you allude to it earlier, it would seem prudent to assign Sections 3–6 (which make up 5 pages of the paper) to an Appendix, and concentrate the readers attention on the primary analysis (the 3 pages of Section 7). That would make for much better flow and argumentation."
- **主题**：F（核心结构性建议：§3–§6 整体移入 Appendix）

---

#### 批注 #35（Page 11）

- **章节位置**：§7 Primary Analysis 章节标题
- **LaTeX 位置**：`main.tex` L515
- **高亮原文**：
  > "**Primary Analysis:**"
- **Reviewer 意见**：（无文字批注，仅高亮——表示注意到这是主分析开始）

---

#### 批注 #36（Page 11）

- **章节位置**：§7 Primary Analysis — "Morning fatal crashes: significant increase"
- **LaTeX 位置**：`main.tex` L523
- **高亮原文**：
  > "**Morning fatal crashes: significant increase. The DiD coefficient for AM (6:00–10:00) fatal crashes is +0.056 per state-day (+25.9%, 95% CI: [+0.015, +0.097], p = 0.007)**..."
- **Reviewer 意见**：
  > "again, for how many days? The first day of DST?, or the first week? or ?"
- **主题**：A

---

#### 批注 #37（Page 11）

- **章节位置**：§7 Primary Analysis — "PM and fall: null"
- **LaTeX 位置**：`main.tex` L525
- **高亮原文**：
  > "**PM and fall: null. PM (4:00–7:00 PM) fatal crashes show no significant change (−0.014, p = 0.435). The fall-b**..."
- **Reviewer 意见**：
  > "why not report the results for 10am–1pm, and 1–4pm? That would be very helpful"
- **主题**：G（建议补充 10–13、13–16 时段结果）

---

### Page 12 — Figure: Raw crash counts

#### 批注 #38（Page 12）

- **章节位置**：§6.9 Raw Data Visualization — Figure（Raw crash counts）
- **LaTeX 位置**：`main.tex` L500（Figure caption）
- **高亮原文**：
  > "**Figure 6: Raw crash counts around DST transition dates. The vertical dashed line marks the transition date. Visual inspection reveals seasonal trends in crash counts that are com**..."
- **Reviewer 意见**：
  > "I don't see any noticeable seasonality here. For sure, weekly cycles, but not related to weather. N=6 is largely flat from −14 to +8, and then drops 4% over the last week or so. Tempe starts and ends about the same level. Need to provide better explanation here (and better still, a seasonality factor could have been included in the model)"
- **主题**：B + 图表解读分歧（Reviewer 看不出图中所声明的季节性）

---

### Page 13 — AM-Specific Robustness

#### 批注 #39（Page 13）

- **章节位置**：§7 AM-Specific Robustness — Table 6（AM bandwidth sensitivity，±7 days 行）
- **LaTeX 位置**：`main.tex` L587（Table 6 第一数据行）
- **高亮原文**：
  > "**±7 days +0.076 +35% 0.014 < 0.001 8,415**"
- **Reviewer 意见**：
  > "Provide the same for shorter bandwidths (e.g., 3 days, and 1 day)"
- **主题**：G（更窄带宽：±3、±1 天）

---

#### 批注 #40（Page 13）

- **章节位置**：§7 AM-Specific Robustness — Control state exclusion 段
- **LaTeX 位置**：`main.tex` L605
- **高亮原文**：
  > "...**result survives** the exclusion of either control state individually..."
- **Reviewer 意见**：
  > "it survives, but the impact is quite significant. Any discussion on why the Hawaii effect is so different to Arizona?"
- **主题**：E + 解释 AZ-only（+37%）vs HI-only（+14%）的差异

---

### Page 14 — Discussion: Reconciling with Prior Literature

#### 批注 #41（Page 14）

- **章节位置**：§8.1 Reconciling with Prior Literature（"upward seasonal trend"）
- **LaTeX 位置**：`main.tex` L644
- **高亮原文**：
  > "...**In March, crash counts typically exhibit an upward seasonal trend driven by increasing driving exposure (longer daylight, improving weather, spring break travel) and other factors. Without**..."
- **Reviewer 意见**：
  > "This impact should be documented — what is the rate of growth per day? Cite some references."
- **主题**：I + 量化诉求（请给出每日增长率，并引用文献）

---

#### 批注 #42（Page 14）

- **章节位置**：§8.1 Reconciling with Prior Literature（Smith 2016 段末）
- **LaTeX 位置**：`main.tex` L646
- **高亮原文**：
  > "...smaller than the **5–7% estimated for fatal crashes**."
- **Reviewer 意见**：
  > "Based on a week. The first day effect will be larger"
- **主题**：A + H（再次强调 5–7% 是周维度，单日效应应更大）

---

### Page 15 — Discussion / Limitations

#### 批注 #43（Page 15）

- **章节位置**：§8.2 Reconciling the City–FARS AM Conflict（severity composition 第 1 点）
- **LaTeX 位置**：`main.tex` L655
- **高亮原文**：
  > "**The spring-forward sleep disruption may reduce minor morning crashes (e.g., because fewer drowsy drivers attempt the commute, reducing exposure) while simultaneously increasing the severit**..."
- **Reviewer 意见**：
  > "Would be helpful to expand on this discussion beyond Dinges et al. More clinical commentary?"
- **主题**：I + 临床文献拓展

---

#### 批注 #44（Page 15）

- **章节位置**：§8.2（"speculative" 自评）
- **LaTeX 位置**：`main.tex` L662
- **高亮原文**：
  > "**We stress that these explanations are speculative**..."
- **Reviewer 意见**：
  > "Good point"
- **主题**：I（认可）

---

#### 批注 #45（Page 15）

- **章节位置**：§8.2（city sample composition 第 2 点）
- **LaTeX 位置**：`main.tex` L657
- **高亮原文**：
  > "...**Morning crashes in dense urban areas may respond differently to the clock shift than morning crashes on high-speed rural highways, which dominate FARS fatalities**..."
- **Reviewer 意见**：
  > "Would be good to have more detail (e.g., studies, or commentary) on this as well."
- **主题**：I + 文献拓展（城乡差异）

---

#### 批注 #46（Page 15）

- **章节位置**：§8.3 Limitations — 第 1 点
- **LaTeX 位置**：`main.tex` L722
- **高亮原文**：
  > "**Single control city.**"
- **Reviewer 意见**：
  > "Agreed that this is an important, and serious limitation"
- **主题**：I（认可 limitation 的重要性）

---

#### 批注 #47（Page 15）

- **章节位置**：§8.3 Limitations — 第 5 点（Crash counts, not rates）
- **LaTeX 位置**：`main.tex` L730
- **高亮原文**：
  > "**5. Crash counts, not rates. Our estimates capture changes in crash counts rather than crash rates per unit of traffic exposure. If DST transitions alter driving volume or timing, this could affect**..."
- **Reviewer 意见**：
  > "Absolutely this is a key point. You should report traffic data for the 7 cities. It's possible that it could be quite varied (e.g., related to sport season end/start) for dates around the timing of DST start and end"
- **主题**：C（与 Reviewer 2 的 R2-1 一致：必须补交通量数据）

---

### Page 16 — Table: Literature Comparison

#### 批注 #48（Page 16）

- **章节位置**：Table 7 — Comparison with existing DST–crash literature（caption）
- **LaTeX 位置**：`main.tex` L674（Table caption）
- **高亮原文**：
  > "**Comparison with existing DST–crash literature**"
- **Reviewer 意见**：
  > "Great table, but you must note the bandwidth (time period) for each of these"
- **主题**：H（与 R1-汇总-1 一致：文献对照表必须加带宽列）

---

## 四、共性问题总结（用于起草 Response Letter）

> 以下九条是两位 Reviewer 在多个位置反复重申的**核心共性诉求**，按重要性排序。Response Letter 必须逐条正面回应。

### 共性 1：**全部系数/百分比必须明示 bandwidth**（出现 ≥ 10 次）

- 涉及批注：#1, #3, #5, #6, #9, #10, #26, #36, #42, #48；R1-汇总-1
- 行动项：
  - **Abstract / Introduction** 中所有数字（+7.8/day、+26%、−5.0%、+0.056/state-day 等）首次出现时**立即标注时间窗口**（±14 天窗口内的累积 / 第一天 / 6–10am 4 小时窗口）；
  - **Table 7（lit comp）必须新增"Bandwidth / Time period"列**；
  - 在 §1 引言处补一段"时间窗口约定"说明，避免读者猜。

### 共性 2：**显式建模 seasonality + day-of-week（含交互）**

- 涉及批注：#2, #13, #38；R1-汇总-3；R2-1（间接）
- 行动项：
  - 在主 DiD 模型中加入 month/week-of-year 固定效应、day-of-week FE 及其与 Post 的交互；
  - 与现有"city + year + DOW"FE 规格对比，证明结论稳健；
  - 在 §2.2 公开承认非 DST 控制城市间存在天气、时区位置、纬度差异。

### 共性 3：**补充交通量数据（crash rates 而非 counts）**

- 涉及批注：#18, #19, #20, #47；R1-汇总-2；R2-1
- 行动项：
  - 为 7 个城市（或退一步，州级）匹配**日均 VMT / AADT** 等交通量代理；
  - 报告 crash **rate**（per mile）的 DiD 估计，与 crash **count** 并列；
  - 如数据不可得，明示该局限并讨论方向性偏误。

### 共性 4：**解释 city-level 与 FARS 在 6–10 AM 上的方向矛盾**

- 涉及批注：#7, #8, #31, #40；R2-2
- 行动项：
  - 在 §1.6 / §8.2 提前预告该矛盾（不只在 Discussion 才提）；
  - 量化对比 −5.0% (city) vs +26% (FARS)；
  - 给出 severity composition / city sample composition / identification credibility 三层解释，并补充临床/城乡差异文献。

### 共性 5：**结构重排：city-level 分析移入 Appendix**

- 涉及批注：#21, #25, #34；R1-汇总-4
- 行动项：
  - 将 §3 Data、§4 Empirical Strategy、§5 Results、§6 Robustness 中针对 city-level 的部分整合为 Appendix A/B；
  - 正文主线改为：Introduction → (简短 Data 概述) → FARS Primary Analysis → Discussion → Conclusion。

### 共性 6：**补全 city-level 的 6–10 AM 分析（或坦诚解释为何不可行）**

- 涉及批注：#14, #17, #19, #20, #23, #24, #28
- 行动项：
  - 用已有的小时级数据**实际跑一遍** city-level 6–10am DiD，至少作为 robustness；
  - 若 Tempe 体量过小导致估计不可信，**明示放弃该对照**并给出 power 计算；
  - 修正 §3.2 与 §4.6 之间的"日级聚合 vs AM/PM 拆分"内部矛盾。

### 共性 7：**报告更细的时间分组与更窄的 bandwidth**

- 涉及批注：#29, #32, #37, #39；R2-4（隐含）
- 行动项：
  - 补充 **±1 天、±3 天** 的 bandwidth 结果（city + FARS）；
  - 补充 **10am–1pm、1pm–4pm** 时段 DiD；
  - 讨论 hourly 检验 mechanical redistribution 假设的可行性；
  - 在 Method 中显式处理"Spring-Forward Sunday = 23h、Fall-Back Sunday = 25h"的小时数归一化问题（R2-4）。

### 共性 8：**FARS 严重性陷阱（severity trap）公开化**

- 涉及批注：（R2-2 专论）
- 行动项：
  - 在 Abstract、§1、§8 多处明示 FARS 仅覆盖致命事故 → 推广受限；
  - 增加非致命 injury crash 的辅助分析（若 NHTSA CrashStats 等可得）；
  - 避免使用"DST 增加事故"这类宽泛表述，统一改为"DST 增加致命事故"。

### 共性 9：**修正 "51 states" 表述 & 统一 city×year vs state+year FE 的说明**

- 涉及批注：#4, #15
- 行动项：
  - 全文将"all 51 states"改为"all 50 U.S. states and the District of Columbia"或"51 states (including DC)"；
  - 在 §4.2 / §7 解释为何 city-level 用 city×year FE 而 FARS 用 state + year FE（与聚类层数和样本量有关）。

---

> **下一步建议**：基于上述共性 1–9 起草 `Response_Letter_template/` 下的逐条回复；优先处理共性 1（带宽）、共性 3（交通量）、共性 5（结构重排），这三项是两位 Reviewer 共同的最高优先级诉求。
