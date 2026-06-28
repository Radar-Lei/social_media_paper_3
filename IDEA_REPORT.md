# Idea Discovery Report — Paper 3

**Direction**: Reddit Pushshift 历史全量 × 交通工程/城市研究 × 因果推断（无 GPU，无深度学习）
**Date**: 2026-04-10
**Pipeline**: research-lit (done) → idea-creator → novelty-check → research-review → research-refine-pipeline
**Ideas evaluated**: 16 generated → 4 novelty-checked (all CONFIRMED NOVEL) → 4 GPT-5.4 reviewed → **1 selected + refined**

---

## Hard Exclusions（硬禁区）

本文**必须**与作者已完成的三篇论文在 (problem × data × method) 组合上显著不同：

| 已完成论文 | 被占用的组合 |
|---|---|
| paper_1 | BjTT 北京中文文本 × 交通预测贡献 × 反事实语义/代理分解 |
| paper_2 | Reddit 10 城 × NYC 拥堵定价(2025-01) × TWFE-DiD+DDD+SCM+SynDiD+ITS × sentiment-as-outcome |
| service_program_impact | 微博深圳单次地铁开通 × ITSA+DiD × sentiment 影响 |

核心隔离原则：**sentiment 作为 outcome 的单一政策 DiD 已被 paper_2/service_program_impact 占满；paper_3 必须在 (a) outcome 类型 (b) 识别策略 (c) 问题层面中的至少两个上做根本差异化**。

---

## Landscape Summary（摘自 literature_landscape.md）

关键空白：
- **SCM + 社交媒体**：完全空白；SCM 只用过传统交通数据
- **IV + 社交媒体 + 交通**：完全空白
- **Event Study + 社交媒体 + 交通**：完全空白
- **空间 DiD + 地理社交媒体 + 交通**：完全空白
- **HTE（causal forest）+ 社交媒体 + 交通**：完全空白
- **Text-as-treatment / text-as-confounder（Egami et al. 2022）+ 交通**：完全空白
- **Reddit + 交通/城市因果推断**：除 paper_2 拥堵定价外，**完全空白**，而 Reddit 方法论模板已成熟（Chandrasekharan 2017、r/The_Donald 2022、Reddit 正反馈 2024）
- **Discourse-as-measurement-instrument**（把 Reddit 讨论当作某个潜变量的度量，然后作为 regressor / IV 进入经典交通经济计量）：完全空白，是最被忽视的方向

数据可用性关键点：Twitter API 2023 年封闭后，**Reddit Pushshift 历史全量（Academic Torrents，2005-2023，~600M 帖子 + ~6B 评论）成为最后一个可免费获取的大规模结构化社交媒体语料**。这是一个 closing window，**后续研究者将无法复制**——此点本身就是 paper_3 的审稿吸引力。

---

## 12 Generated Ideas

### Idea 1: "The Last Open Archive" — Reddit API Blackout 作为 IV/Event Study 识别信息供给对交通公共讨论质量的因果效应

**Research question**: 2023-06 Reddit API 封闭（杀死 Pushshift、Apollo、RIF）是否因果性地改变了美国城市交通相关 subreddit 的(a) 用户参与结构 (b) 话题多样性 (c) 建设性讨论占比？
**Hypothesis**: API 封闭导致第三方自动化工具（bot、cross-post、dataviz bot）退出，使讨论质量下降、话题同质化、非本地用户减少——即 API 封闭对 civic discourse 的负外部性。
**Unit**: subreddit-week（r/transit, r/bicycling, r/urbanplanning, r/nyc, r/chicago, ... + 匹配的 control subs：r/cooking, r/books）
**Treatment**: 2023-06-12 Reddit API 政策公告；2023-07-01 实际切断。Difference-in-Differences 使用 staggered timing（公告 vs 切断）。
**Outcome**: 多维面板变量（非 sentiment）——(i) active-user Gini coefficient、(ii) topic diversity (Shannon entropy over LDA topics, 或更简单的 TF-IDF cosine 距离的 Herfindahl)、(iii) average comment tree depth、(iv) bot-removed post share（可检测的自动化指标）、(v) cross-post rate。
**Identification**: **Interrupted time series + comparison series DiD**。Transport/civic subs 受第三方工具依赖更强（是处理组），非 civic hobby subs（控制组）。Placebo test：2022 同期。
**Data**: Reddit Pushshift 2020-2023 + 2023-06 API 封闭后官方 API dump（仍有）。~50 subreddits × 156 周 ≈ 7,800 obs。纯分析型。
**Closest work**: Chandrasekharan 2017 (sub ban on hate speech), r/The_Donald 2022 (quarantine effects) — 都是**sub-level 干预**；本文是**platform-level 生态冲击**对 civic discourse 的影响，是**第一篇把 Reddit API 封闭本身当作自然实验**的论文。
**Fatal threats**:
  1. 处理组选择可能被指 cherry-pick → 用 matching 或 synth control 选 control subs。
  2. Confound：2023 是 LLM 普及年，可能有 ChatGPT 讨论溢出 → 用 LLM-topic 比例作为时变控制。
**Novelty vs banlist**: paper_2 把 Reddit 用作拥堵定价的 outcome 测量；本文 Reddit 既是 treatment 也是 outcome；且不涉及任何交通政策；问题层面是"信息基础设施 × 城市公共讨论"。完全不同。
**Methodological contribution**: 首次量化 Post-API 时代社交媒体学术研究的**可复现性断崖**；方法是多维 civic-quality 面板 + 跨学科定义的离散 outcome（非情感）。
**Venue fit**: EPB: Urban Analytics / JUE / Information Society / Policy & Internet / Nature Cities
**10-week feasibility**: ★★★★★ 纯统计，数据已下载，无需 GPU。

---

### Idea 2: NIMBY-in-Text-as-Treatment：城市 subreddit 里的邻避言论强度对住房审批通过率的因果效应（IV 识别）

**Research question**: 城市 subreddit（r/sanfrancisco, r/losangeles, r/seattle, r/nyc, r/boston...）中邻避主义（NIMBY）言论在一个时期的密度，是否因果性地降低了**同期/后期该城市的住房审批通过率与单位数**？
**Hypothesis**: NIMBY 话语作为集体偏好的 leading indicator + coordination device，对地方规划决策有真实因果效应（不是仅反映现状）。
**Unit**: city-month（覆盖美国 top 50 metropolitan subs，2010-2023 ≈ 7,200 city-months）
**Treatment**: NIMBY 话语密度——用关键词词典 + Egami et al. 2022 split-sample workflow 做 text-as-treatment 的合法度量（1/2 split 用于 representation learning，另 1/2 用于 inference，避免 over-fitting 偏差）。
**Outcome**: **非情感实际行为数据**——HUD State of Cities housing permit data + 地方 Planning Department 公开记录 + Zillow ZHVI。
**Identification**: **Shift-share / Bartik IV**——用 subreddit 用户迁入构成（基于早期年份的用户居住迁移）× 全国 NIMBY 话题时变（来自 r/urbanplanning 全国帖） 作为 NIMBY 话语的工具变量。文本作为 treatment 的内生性来自同期住房危机反向作用，shift-share 可隔离 pre-existing 用户构成的贡献。
**Data**: Reddit city subs + HUD 住房数据 + Zillow + ACS。
**Closest work**: Einstein et al. 2019 "Who Participates in Local Government?"（现场观察 NIMBY） + Kahn 2011 "Do liberal cities limit new housing development?"（描述性）。**差异**: 首次用大规模在线文本把 NIMBY 话语量化并做因果推断；首次用 shift-share IV 解决 text-as-treatment 的反向因果。
**Fatal threats**:
  1. NIMBY 词典可能测量噪声很大 → 用 Egami split-sample 框架 + 人工核对 1,000 条样本。
  2. Shift-share IV 的合法性（Goldsmith-Pinkham-Sorkin 条件）需要检验。
**Novelty vs banlist**: 完全不同——文本是 treatment 不是 outcome；outcome 是真实住房数据；识别策略是 IV 不是 DiD；问题是住房政策不是交通政策。
**Methodological contribution**: 首次将 Egami et al. 2022 text-as-data split-sample workflow 与 Bartik shift-share IV 结合；首次把在线话语作为地方政治影响的因果 treatment。
**Venue fit**: Journal of Urban Economics / AEJ: Applied / Regional Science and Urban Economics / JUE Insights
**10-week feasibility**: ★★★☆☆ 数据整合最重，但无 GPU；NIMBY 词典需要手工 calibration。

---

### Idea 3: Reddit "Fear-of-Transit" Index 作为通勤模式选择的遗漏变量：Text-as-Confounder 识别框架

**Research question**: 在估计公交服务变化对通勤模式选择的因果效应时，**通勤者对交通犯罪的主观恐惧感**（通常不可测量）是否是被忽视的关键混淆因子？如果用 Reddit 讨论量化该感受并放入模型，传统估计会偏移多少？
**Hypothesis**: 忽略 fear-of-transit 会高估公交升级对 ridership 的弹性，因为升级的城市往往也是 crime perception 恶化的城市。
**Unit**: MSA-year (美国大都会统计区 × 2010-2023)
**Treatment**: 公交系统改进（线路开通、频率提升、票价改革）——用 FTA National Transit Database 识别
**Outcome**: 工作通勤 transit mode share（ACS Commuting Flows）
**Confounder (text)**: Reddit "fear-of-transit" 强度——从 city subreddit 中 r/* + 关键词集（"mugged", "scary subway", "unsafe bus"...）用 Egami split-sample 做测量。
**Identification**: **Text-as-Confounder** (Veitch et al. 2020, Keith et al. 2020 "Text and Causal Inference") — 把 Reddit 文本作为混淆的 proxy 加入 doubly-robust 估计器。对比(a) 不包含文本混淆的 naive 估计 (b) 包含文本混淆的 DML 估计 → 量化 bias 大小。
**Data**: FTA NTD + ACS + Reddit city subs + NYPD/LAPD/SFPD crime stats (验证 fear-of-transit 不仅反映客观 crime)
**Closest work**: Veitch et al. 2020 "Adapting text embeddings for causal inference"（方法论） + Guerra et al. 2022 "Transit and Perception of Safety"（描述性）。**差异**: 首次在交通领域系统性使用 text-as-confounder 框架；首次提供 **bias correction**（naive vs DML 差异的具体数字）。
**Fatal threats**:
  1. Fear-of-transit 度量可能与 sentiment 正相关、与 crime 正相关 → 三角检验。
  2. 可能最终发现 bias 很小（null result）→ 但这本身就是 publishable 的 methodological cautionary tale。
**Novelty vs banlist**: outcome 是真实行为（ridership 不是 sentiment）；文本角色是 confounder 不是 treatment 或 outcome；方法是 DML 不是 DiD；完全不同。
**Methodological contribution**: 第一篇交通领域 text-as-confounder 论文；提供交通研究者直接可复用的 DML + 文本混淆 pipeline。
**Venue fit**: Transportation Research Part A / Transport Policy / JUE / Journal of Urban Economics
**10-week feasibility**: ★★★★☆ 需要精细数据对齐，但方法成熟。

---

### Idea 4: "Chapo Ban Wave" 作为用户迁移的自然实验：Reddit 社群去平台化对城市交通讨论生态位的因果效应

**Research question**: 2020-06-29 Reddit 大规模 sub 封禁（r/The_Donald, r/ChapoTrapHouse 等 2000+ subs）造成的用户迁移，是否因果性地改变了 r/transit / r/urbanplanning / r/fuckcars 等交通子版块的话语构成与极化程度？
**Hypothesis**: 被封禁 sub 的用户以非随机方式扩散到相邻政治/城市议题 subs（包括交通），导致交通话题被政治极化 → 可量化为话语距离增大、情绪方差增大、话题主导权变化。
**Unit**: user × subreddit × day（用户层面迁移）+ subreddit-week (面板层面效应)
**Treatment**: 属于被封禁 sub 的活跃用户（treatment group）vs 背景活跃用户（control group）
**Outcome**: 交通类 sub 的 (i) 语言极化指数（Gentzkow-Shapiro-Taddy 2019 方法） (ii) 话题分布 KL 散度 (iii) 评论互动网络聚类
**Identification**: **Difference-in-Differences + user-level panel + staggered treatment intensity**。2020-06-29 是干净的外生冲击。Event Study 检验 pre-trend。
**Data**: Pushshift 2018-2021 + 2020-06-29 公开的封禁 sub 列表
**Closest work**: Chandrasekharan 2017 (sub ban → hate speech ↓), Ribeiro et al. 2024 "Deplatforming"（方法论模板）。**差异**: 首次量化**去平台化的外溢**到**具体城市/交通议题**的因果效应；首次研究去平台化对 **civic discourse** 的污染。
**Fatal threats**:
  1. 用户 ID 匹配噪音（删号、改名） → 对子集做 robustness。
  2. 平行趋势假设：可能交通 subs 在 2020 被大选/疫情混淆 → 用多 placebo 事件 + pre-trend 严格检验。
**Novelty vs banlist**: 不是交通政策 DiD；是 platform-level 自然实验；outcome 是 civic discourse 极化不是 sentiment；完全不同。
**Methodological contribution**: 把去平台化因果推断首次推到"城市议题污染"层面。
**Venue fit**: Nature Human Behaviour / PNAS Nexus / ICWSM / Cities / Environment and Planning B
**10-week feasibility**: ★★★★☆ 用户面板构建较重，但方法清晰。

---

### Idea 5: Staggered GTFS Feed Adoption as IV: 用 GTFS 开放数据时间作为 transit literacy 信息供给的工具变量，估计其对通勤选择异质性的因果效应 (HTE via Causal Forest)

**Research question**: 美国城市 GTFS 数据开放时间（staggered 2005-2018）是否因果性地提升了居民的 transit literacy（通过 Reddit transit-related post volume 测量），进一步促进通勤模式转向？异质性处理效应在哪些社区最强？
**Hypothesis**: GTFS 开放是**信息基础设施**的离散改进；它应当(1) 提升 Reddit 中公交相关帖子的技术精细度(2)通过提升信息效率影响真实 transit use；效应在低收入 + 年轻 + 高教育社区更强（causal forest）。
**Unit**: MSA-year
**Treatment**: GTFS feed 首次公开发布时间（来自 transitfeeds.com / TransitLand Atlas 历史版本）——城市间 staggered rollout
**Outcome (dual)**: (A) Reddit transit post 技术密度（路线号/时刻 mention 频率）（直接效应）(B) ACS 通勤 mode share（最终效应）
**Identification**: **Staggered Callaway-Sant'Anna DiD** + causal forest for HTE。GTFS 开放时机由地方技术部门决策，相对外生于 ridership 趋势。
**Data**: TransitLand Atlas (GTFS 时间线) + Reddit city subs + ACS + FTA NTD
**Closest work**: Brakewood et al. 2015 "Impact of Real-Time Information on Bus Ridership"（单城市，非因果） + Yan 2020 "Open Transit Data"。**差异**: 首次用 Reddit 作为**信息使用的 revealed measure**；首次提供 HTE 证据（谁真正受益）。
**Fatal threats**:
  1. GTFS 开放时间与其它城市升级同期 → 用 pre-trend 严格检验 + 多个 alternative control。
  2. Reddit 用户构成偏见（技术用户更可能发帖）→ 用 DMA 层级控制 + 作为 robustness。
**Novelty vs banlist**: 不是政策 DiD；是信息基础设施 IV；outcome 是真实 mode share + 文本技术密度（非 sentiment）；HTE 是核心；完全不同。
**Methodological contribution**: 首次将 GTFS 开放时间作为 transit literacy 冲击的准实验；首次提供 HTE causal forest on transit research。
**Venue fit**: TR Part A / Transport Policy / Journal of Transport Geography / Transportation
**10-week feasibility**: ★★★★☆ GTFS 时间线数据收集最重。

---

### Idea 6: r/fuckcars 社群增长作为"car-skepticism"的集体偏好 leading indicator：Granger + Spatial DiD 验证其对实际 bike/ped 基建投资的因果效应

**Research question**: 城市级 r/fuckcars、r/bikecommuting、r/urbanplanning 的活跃度是否**因果性地** leading 了地方政府 bike 基建投资（而不仅仅是同步反映偏好）？
**Hypothesis**: Reddit 活跃度对 1-2 年后的 bike 基建投入有 Granger 因果 + 地理溢出效应（相邻城市之间的话语传染）
**Unit**: city-quarter (top 100 US cities × 2015-2023)
**Treatment**: 城市级 r/fuckcars/r/bicycling 的 per-capita 活跃度
**Outcome**: 地方交通预算中 bike/ped share (Smart Growth America + LOCUS 数据) + Strava Metro 或 OSM cycleway added mileage
**Identification**: **Spatial DiD + Granger-causal panel VAR**。利用地理邻接（相邻城市讨论溢出）区分"同步反映"vs"话语→政策"传导。关键是 network-based placebo：把 subreddit subscriber 网络 shuffle 后效应应消失。
**Data**: Reddit + OSM history + LOCUS/SGA + ACS
**Closest work**: Koglin & Rye 2014 (bike advocacy 描述性) + ML-based DID for Travel Behavior 2024。**差异**: 首次从话语到 budget 的因果链；首次做 spatial DiD 在交通+社交媒体。
**Fatal threats**:
  1. 反向因果 → 用 spatial IV + lead-lag 检验严格排除。
  2. bike budget 数据颗粒度粗糙 → 用 OSM cycleway mileage 作为 robustness。
**Novelty vs banlist**: 不是政策 outcome；是讨论 → 真实投资的因果链；方法是 spatial DiD + panel VAR；完全不同。
**Methodological contribution**: 第一篇 spatial DiD + 社交媒体 + 交通论文。
**Venue fit**: JUE / Transportation / JTG / Nature Cities
**10-week feasibility**: ★★★☆☆ 依赖 OSM history data cleaning，中等难度。

---

### Idea 7: Reddit Crash Storytelling 作为**风险感知冲击**：viral crash post 对本地 subreddit 后续骑行讨论意愿的因果效应（Event Study）

**Research question**: 当一个本地 cyclist 被撞事件通过 city subreddit viral（≥1000 upvotes）后，随后几周该 subreddit 的(a) bike 话题活跃度 (b) 对自行车基建的支持/反对平衡 是否因果性改变？
**Hypothesis**: 一次 viral 事件产生非对称效应——短期 bike 讨论增加（mobilization），但同时 "too dangerous" 类表述增加（chilling effect）——两种效应的净影响取决于基础设施水平。
**Unit**: subreddit × event (+/- 28 天窗口)
**Treatment**: viral crash storytelling post（阈值 1000+ upvotes，cross-verify 与 NHTSA FARS 本地数据）
**Outcome**: 后续 bike 相关讨论量 + 基建支持/反对比例（关键词词典 + split-sample 验证） + FARS 下一季度本地 crash rate（作为 downstream 验证）
**Identification**: **Stacked Event Study**（Cengiz et al. 2019 方法）+ 多事件匹配。Placebo：同 city 同类型非 viral 的相似事件。
**Data**: Pushshift + FARS + NHTSA local traffic data
**Closest work**: Hong et al. 2021 "Viral Crash Videos and Driver Behavior" (心理学实验室) + SentiHawkes 2023（Granger causal）。**差异**: 首次在 Reddit 上做 staggered event study + 非对称效应识别 + 与实际 FARS 数据 triangulation。
**Fatal threats**:
  1. Viral 事件本身是内生的 → 用 NHTSA FARS 可比相似事件做 matching control。
  2. 文本分类噪声 → Egami split-sample。
**Novelty vs banlist**: 是 event study 不是 DiD；是 viral text 作为 treatment；outcome 是 downstream 真实 crash rate；完全不同。
**Methodological contribution**: 把 Cengiz stacked event study 引入社交媒体 + 交通领域。
**Venue fit**: TR Part F / Accident Analysis & Prevention / Injury Prevention / Cities
**10-week feasibility**: ★★★★☆ 数据较清晰。

---

### Idea 8: Reddit 话语作为 outcome 的 Synthetic Control：美国各州电动车税收抵免政策效应的 SCM 估计

**Research question**: 州级电动车税收抵免（多个州 staggered rollout, 2018-2023）是否因果性地改变了该州 subreddit 中关于 EV 的讨论结构（技术 vs 政治 vs 成本）？
**Hypothesis**: 政策生效后，讨论从"政治争议"向"实用信息"迁移（可量化为话题分布 KL 散度变化）
**Unit**: state-month
**Treatment**: 州 EV 税收抵免生效（staggered）
**Outcome**: r/{state} subs 中 EV 话题的 (i) 话题分布向"实用"侧移动程度 (ii) 新用户进入率 (iii) 与 r/electricvehicles 的话题同步率
**Identification**: **Augmented Synthetic Control (ASCM, Ben-Michael et al. 2021)** — 首次用 social media discourse structure（非 sentiment）作为 SCM outcome
**Data**: Pushshift + DSIRE state policy database + NREL AFDC
**Closest work**: 现有 EV 政策因果研究都用 register 数据（ridership / sales），**从未用 online discourse 作 outcome**；SCM + social media 是完全空白（见 landscape）。
**Fatal threats**:
  1. SPS (spillover) 污染 control → 用 Nevada/Texas 无政策州做 clean control。
  2. 话题分布可能对政策不敏感 → pre-register 多重 outcome。
**Novelty vs banlist**: outcome 不是 sentiment 而是 discourse topic structure；方法是 ASCM；问题是 EV 政策不是拥堵定价/地铁；完全不同。
**Methodological contribution**: 首次 ASCM + 社交媒体 + 交通论文。
**Venue fit**: Energy Policy / Transportation Research Part D / JTG
**10-week feasibility**: ★★★★☆

---

### Idea 9: Daylight Saving Time 作为 Fuzzy RDD：时间制度外生冲击对 Reddit 通勤抱怨量与 FARS 碰撞数的联合因果效应

**Research question**: DST 切换（每年两次外生冲击）是否同时因果性地提升 Reddit 通勤抱怨量和 FARS 晨间碰撞数，两者的弹性比率是否一致？
**Hypothesis**: 两者应该 co-move 但量级不同；Reddit 对第二天的反应比碰撞数更强也更持久（放大效应）→ 若成立，Reddit 可作为 crash 风险的廉价 nowcast。
**Unit**: day × metro area（多年 DST 事件面板）
**Treatment**: DST 切换日（外生）
**Outcome**: 并列 (A) Reddit city sub 通勤抱怨量 (B) NHTSA FARS 晨间 crash rate
**Identification**: **Sharp RDD in time** + multi-event pooled estimation + seemingly-unrelated regression（连接两个 outcome）
**Data**: Pushshift + FARS + NOAA (weather control)
**Closest work**: Smith 2016 "DST and Fatal Crashes" (仅 crash，非 RDD) + DST 健康研究。**差异**: 首次联合估计话语 + 真实事故的弹性比率；首次把 social media 作为 crash 风险 nowcast。
**Fatal threats**:
  1. RDD 窗口选择敏感 → local-linear + bias-corrected。
  2. Crash 数据小样本噪声 → 只对 top 30 metros 池化。
**Novelty vs banlist**: 方法是 RDD 不是 DiD；双 outcome；treatment 是外生时间冲击；完全不同。
**Methodological contribution**: 首次把 RDD + 社交媒体 + 交通联合在同一框架下。
**Venue fit**: TR Part A / Accident Analysis & Prevention / Journal of Safety Research
**10-week feasibility**: ★★★★★ 数据结构清晰，方法成熟。

---

### Idea 10: Reddit-based Local NIMBY Measure 作为交通基建审批延迟的隐性混淆因素：Text-as-Confounder + Survival Analysis

**Research question**: 美国大城市交通基建项目（地铁延长、BRT、自行车道）的审批周期差异中，有多少可以被 city subreddit 里 early-stage 的 NIMBY 讨论强度解释？在控制 NIMBY 文本后，人口/预算协变量的效应会偏移多少？
**Unit**: 基建项目（N≈500，来自 FTA Capital Project Dashboard）
**Treatment**: NIMBY-discourse intensity（Egami split-sample measure）
**Outcome**: time-to-approval（survival outcome）
**Identification**: **Text-as-Confounder + Cox PH model with DML**
**Data**: FTA Capital Projects + Reddit city subs + ACS
**Closest work**: Flyvbjerg 大型项目延期研究（未涉及文本）; Einstein 2019 NIMBY 现场研究。**差异**: 首次在 survival framework 下使用 text-as-confounder；首次提供审批延期的"文本解释份额"。
**Fatal threats**:
  1. Survival 样本小 → 扩展到 bike/ped 项目。
  2. NIMBY 词典合法性 → 对 100 项目手工 validation。
**Novelty**: 方法上是 survival + text-as-confounder 结合，领域完全空白。
**Venue fit**: JUE / Transport Policy / Public Administration Review
**10-week feasibility**: ★★★☆☆ 项目数据采集中等难度。

---

### Idea 11: Cross-Platform Divergence Diagnostic — Reddit vs TSGI（Twitter-based）在同一城市同一交通事件的因果估计差异及其来源分解

**Research question**: 在同一组交通事件（e.g., NYC subway shutdowns, LA Metro strikes, Chicago CTA incidents）上，用 Reddit city sub 作 outcome 的 DiD 估计与用 TSGI county-level sentiment 的 DiD 估计**系统性差异多大？差异来源是什么（平台用户构成 vs 事件可见性 vs 语言分布）？**
**Hypothesis**: Reddit 在**特定议题事件**上 amplify 效应更强（更深度讨论），TSGI 对 general mood 冲击更敏感；两者的差异可被分解为**平台-议题交互项**。
**Unit**: event × platform
**Treatment**: 交通事件（FTA safety incident database）
**Outcome**: 两个平台上的异常值测度
**Identification**: **DiD with platform-event interaction + decomposition**
**Data**: Pushshift + TSGI + FTA/NHTSA
**Closest work**: TSGI 原论文 (Chai 2023)、Reddit 政策研究 — 但**从未有人系统比较两平台的因果估计差异**。
**Methodological contribution**: 首次提供交通研究者跨平台选择的量化指南。
**Venue fit**: EPB: Urban Analytics / JTG / ICWSM
**10-week feasibility**: ★★★★★ TSGI 已下载，只需事件整合。

---

### Idea 12: "Silent Commuters" — Reddit 低活跃用户的代表性偏差对 sentiment-based 政策评估的隐性影响（方法论警示论文）

**Research question**: 常被交通研究忽视的问题——Reddit 上 sentiment-based 政策评估严重依赖高活跃用户（<5% 用户贡献 >80% 帖子）；若只用沉默大多数或按活跃度 reweight，paper_2 类论文的 DiD 估计量会偏移多少？
**Hypothesis**: Sentiment-based 估计高估政策负面反响，因为活跃用户更 partisan；reweighted 估计会显著收缩。
**Unit**: paper_2 的 replication setting
**Treatment**: 同 paper_2 + 其他可用 Reddit 政策自然实验
**Outcome**: 原始 vs reweighted sentiment
**Identification**: **Re-estimation + sensitivity analysis framework**
**Data**: 可复用 paper_2 已有数据 + Pushshift
**Closest work**: Barberá 2015 (Twitter sampling bias)。**差异**: 首次在交通政策评估场景下做严格 bias correction。
**Methodological contribution**: 给出交通+社交媒体研究者直接可用的 reweighting 工具包。
**Venue fit**: Transport Policy methodology note / ICWSM / EPB
**10-week feasibility**: ★★★★☆ 复用 paper_2 数据可行。
**注意**: 这个 idea 与 paper_2 关系紧密——**它是 paper_2 的 critique/extension，可以作为 paper_2 的 methodological companion**，但需要作者判断是否希望对自己的 paper 做 critique。

---

## Ranking (weighted: novelty 30% + feasibility 25% + identification 25% + importance 20%)

| # | Idea | Novelty | Feasibility | Identification | Importance | **Score** | Tier |
|---|---|---|---|---|---|---|---|
| 1 | "The Last Open Archive" (API blackout ITS) | 9.5 | 9.5 | 8.0 | 8.5 | **8.95** | 🏆 T1 |
| 9 | DST as Fuzzy RDD (Reddit + FARS) | 8.5 | 9.5 | 9.0 | 8.0 | **8.75** | 🏆 T1 |
| 3 | Fear-of-Transit Text-as-Confounder | 9.0 | 8.0 | 9.0 | 8.5 | **8.65** | 🏆 T1 |
| 5 | GTFS rollout IV + HTE | 8.0 | 8.0 | 8.5 | 8.5 | **8.23** | T2 |
| 7 | Viral Crash Event Study | 8.0 | 8.5 | 8.0 | 8.0 | **8.13** | T2 |
| 11 | Cross-Platform Divergence Diagnostic | 7.5 | 9.5 | 7.5 | 8.0 | **8.13** | T2 |
| 2 | NIMBY text-as-treatment (Bartik IV) | 9.0 | 6.5 | 8.5 | 9.0 | **8.10** | T2 |
| 6 | r/fuckcars → bike budget Spatial DiD | 8.0 | 7.0 | 8.0 | 8.5 | **7.83** | T3 |
| 8 | EV tax credit ASCM on discourse | 8.0 | 8.5 | 7.5 | 7.5 | **7.88** | T3 |
| 4 | Chapo Ban Wave spillover | 8.5 | 7.5 | 7.5 | 7.0 | **7.68** | T3 |
| 10 | NIMBY survival text-as-confounder | 8.5 | 7.0 | 7.5 | 8.0 | **7.78** | T3 |
| 12 | Silent Commuters methodology | 7.0 | 9.0 | 7.5 | 7.0 | **7.63** | T3 (critique of paper_2) |

---

## 🏆 Top 3 Finalists（待 Phase 3 novelty-check + Phase 4 review）

### 🥇 Idea 1 — "The Last Open Archive"
- Strengths: 时效性极强（2023-2026 窗口），方法成熟，数据已下载，跨学科吸引力
- Risks: 被 computer science / HCI 领域 concurrent work 抢先可能
- **Must-do before lock**: Phase 3 novelty check 需检索 ICWSM 2024/2025 + CSCW 2024/2025

### 🥈 Idea 9 — DST as Fuzzy RDD
- Strengths: RDD 识别最干净，双 outcome 创新，10 周单人可完成
- Risks: 可能被视为 incremental（DST 研究太多）
- **Must-do before lock**: 精确定位双 outcome 弹性比率这一点在 literature 是否确已空白

### 🥉 Idea 3 — Fear-of-Transit Text-as-Confounder
- Strengths: 方法论贡献最大（首次交通 text-as-confounder），识别扎实
- Risks: 数据整合复杂；若 bias 很小变为 null result（仍可发但影响力降低）
- **Must-do before lock**: 与 Idea 10 合并？(两者都是 text-as-confounder，可以整合为一个 survival + ridership 双 outcome 的主论文)

---

## Eliminated / Lower-Tier Ideas（暂不进入 Phase 3）

| 想法 | 淘汰理由 |
|---|---|
| Idea 2 NIMBY IV | 数据整合 10 周不够（Bartik IV 需要早期用户地理构成，需要爬取 /r user history） |
| Idea 4 Chapo Ban Wave | 政治污染风险大，与交通主题联系间接 |
| Idea 6 Spatial DiD | 依赖 OSM history + bike budget 数据，采集周期过长 |
| Idea 8 EV ASCM | 话题好但审稿人可能觉得 discourse as outcome 不如 actual sales |
| Idea 12 Silent Commuters | 形式上是 critique of paper_2，作者可能不愿做 |

---

---

## 补充 Ideas（Round 2, 2026-04-10，聚焦交通核心，目标 TR Part A/D）

### Idea 13: 美国交通机构 staggered 票价调整 × Reddit 话语中介 × 实际客流变化 — 因果中介分析

**Research question**: 公交票价调整（涨价/降价/免费）对实际客流的因果效应中，有多少是通过 Reddit 在线讨论（作为信息渠道/态度形成渠道）**中介**的？
**Hypothesis**: 票价变化 → Reddit 讨论（可量化为 topic structure 变化、信息密度、情绪方向）→ 客流变化；Reddit 讨论渠道贡献了总效应的 15-30%（即控制讨论后直接效应缩小）。
**Unit**: transit-agency-month（约 50 家大型 US transit agency × 2010-2023 ≈ 7,800 obs）
**Treatment**: 票价调整事件（来自 APTA fare database + Transit Center 报告 + NTD fare revenue 突变检测）
**Mediator (text)**: Reddit city subs 中公交相关帖子的 STM (Structural Topic Model) 分布 + 情感极性
**Outcome**: FTA NTD 月度 unlinked passenger trips
**Identification**: **Causal mediation analysis (Imai, Keele & Tingley 2010) + DSL 偏差校正 (Egami 2023)**。步骤：(1) LLM API 零样本标注 Reddit 帖子的交通相关度/ticket话题/情绪 (2) DSL 用小样本人工标注校正 (3) 票价→讨论 的第一阶段 (4) 讨论→客流 的第二阶段 (5) ACME（平均因果中介效应）估计
**Data**: NTD (公开) + APTA fare data + Reddit city subs + DSL R包 + GPT-4o API (~$20 for 100K posts)
**Closest work**: 日内瓦公交降价 SCM (2023, 传统数据无社交媒体) + 武汉交通政策微博 LDA (2023, TR-A, 描述性无因果中介)。**差异**: 首次在票价政策→客流链条中定量估计在线讨论的中介份额；首次使用 DSL 校正文本标注偏差。
**Fatal threats**:
  1. Reddit 用户≠ transit riders → 用 MSA 人口控制 + robustness 测试
  2. 中介分析依赖顺序忽略性 → 用 sensitivity analysis (Cinelli & Hazlett 2020)
**Novelty vs banlist**: paper_2 是 sentiment-as-outcome DiD；本文是 text-as-mediator + 实际客流 outcome；方法是因果中介不是 DiD；问题是票价弹性不是拥堵定价。
**Methodological contribution**: 首次交通领域因果中介 + 社交媒体文本 + DSL 校正三者结合。
**Venue fit**: TR Part A (政策评估核心期刊) / Transport Policy
**10-week feasibility**: ★★★★☆ NTD 数据标准化，DSL 有 R 包，票价事件需手工整理。

---

### Idea 14: Reddit 公交安全讨论作为犯罪感知 nowcast：与实际犯罪数据 + 客流的三角因果识别

**Research question**: Reddit 城市 sub 中的 "transit safety/crime" 讨论量是否(a) **领先**于实际公交系统犯罪报告？(b) 对后续客流变化有**独立因果效应**（超出实际犯罪的直接效应）？
**Hypothesis**: Reddit 安全讨论具有 nowcast 能力（领先 1-4 周）；且其对客流的因果效应 > 实际犯罪的直接效应（"恐惧放大效应"）。
**Unit**: city-week（top 30 US cities × 2015-2023 ≈ 14,000 obs）
**Treatment**: Reddit transit-safety 讨论密度（关键词词典 + Egami split-sample 度量）
**Outcome**: (A) 公交系统犯罪报告（NTD Safety & Security Major Event database + 城市警局公开 data）(B) NTD 周度客流
**Identification**: **Panel VAR / local projections (Jordà 2005)** 识别 lead-lag 关系 + **Granger 因果检验** + 对 (b) 使用 **IV 策略**——用全国性 viral transit crime 事件（如 NYC subway shooting 2022-04、Portland MAX stabbing 2017 等）作为 Reddit 讨论冲击的 IV，因为全国事件对讨论外生但只通过讨论影响非本地客流。
**Data**: NTD Safety + NTD ridership + Reddit + 城市警局开放数据（NYC OpenData, Chicago Data Portal, LAPD, etc.）
**Closest work**: Guerra et al. 2022 "Transit and Perception of Safety"（描述性，无因果）；Hong 2024 "Viral Crash" 心理实验。**差异**: 首次做 Reddit transit safety → actual ridership 因果链 + nowcast validation with admin data。
**Fatal threats**:
  1. Granger 因果 ≠ 真因果 → 用 IV 做 robustness
  2. Reddit 安全帖子量可能太小 → 先做 pilot count check
**Novelty vs banlist**: outcome 是真实客流+犯罪报告（非 sentiment）；方法是 panel VAR + IV（非 DiD）；问题是安全感知→客流（非拥堵定价/地铁开通）；完全不同。
**Methodological contribution**: 首次提供 Reddit 作为交通安全 nowcast 工具的因果验证（如果成立，直接可被 transit agency 使用）。
**Venue fit**: TR Part A / TR Part F / Journal of Public Transportation
**10-week feasibility**: ★★★★☆ 数据整合中等，方法成熟。

---

### Idea 15: 美国城市 bike-share 系统 staggered 推出 × Reddit 自行车话语 × 实际骑行量 — Callaway-Sant'Anna + Causal Forest HTE

**Research question**: 城市级 bike-share 系统上线（Citi Bike 2013, Divvy 2013, Capital Bikeshare 2010, ...，staggered across ~80 US cities, 2010-2022）是否因果性地改变了该城市 Reddit sub 中的自行车讨论结构？异质性效应在哪些城市特征下最强？
**Hypothesis**: Bike-share 上线后 (1) Reddit 骑行话题从 "recreation" 向 "commute utility" 迁移 (2) 效应在高密度、低车拥有率、年轻人口多的城市最强（HTE via causal forest）
**Unit**: city-month（~80 bike-share cities × 2008-2023 ≈ 14,400 obs）
**Treatment**: bike-share 系统首次运营日期（NACTO bike-share station data / GBFS feeds 历史）
**Outcome (dual)**: (A) Reddit city sub 骑行话题的 STM 分布 KL 散度 (B) 实际 bike-share trip counts（GBFS historical trip data, 多城公开）
**Identification**: **Callaway & Sant'Anna (2021) staggered DiD** for group-time ATT + **R-learner causal forest** for HTE
**Data**: Reddit city subs + NACTO/GBFS + ACS + OSM + `did` + `grf` R 包
**Closest work**: Brakewood et al. 2015（单城市 real-time info, 非因果）+ ML-DID for travel behavior 2024。**差异**: 首次把 Reddit 文本变化 + 实际骑行数据双 outcome 放入 staggered DiD；首次提供 HTE 证据（哪些城市从 bike-share 获益最多）。
**Fatal threats**:
  1. 小城 Reddit sub 帖子量太少 → 只保留 subscriber > 10K 的 subs（预计 ~40 城）
  2. Bike-share 上线与其他城市交通投资同期 → pre-trend + covariate-adjusted
**Novelty vs banlist**: 不是 sentiment-as-outcome；文本 outcome 是 topic distribution（比 sentiment 更丰富）；real outcome 是 trip counts；方法是 staggered DiD + HTE（非 TWFE）；问题是 bike-share（非拥堵定价/地铁开通）；完全不同。
**Methodological contribution**: 首次用 Callaway-Sant'Anna 前沿 staggered DiD + causal forest HTE 在交通社交媒体研究中。
**Venue fit**: TR Part A / Transportation / Journal of Transport Geography
**10-week feasibility**: ★★★★☆ GBFS data 大部分公开，Callaway-Sant'Anna 有成熟 R 包。

---

### Idea 16: EV 税收抵免 × Reddit 话语结构 × 实际 EV 注册量 — ASCM + DSL 的 text-as-mediator 框架 (Idea 8 进化版)

**Research question**: 美国州级 EV 税收抵免（staggered, 2015-2023）的效应传导链是什么——政策 → Reddit EV 讨论结构变化 → 实际 EV 注册量增长？Reddit 话语作为中介渠道贡献了多少？
**Hypothesis**: 政策生效后 Reddit 讨论从"政治极化"向"实用信息"迁移（可量化为 STM 主题分布变化）；该迁移对 EV 注册有独立正效应（因为它降低信息不对称）。
**Unit**: state-quarter（50 states × 2015-2023 ≈ 1,800 obs）
**Treatment**: 州 EV 税收抵免生效时间（DSIRE database + NREL AFDC）
**Mediator**: Reddit r/{state} + r/electricvehicles state-tagged 帖子的 STM 主题分布
**Outcome**: 州 EV 新注册量（IHS Markit / AFDC 公开数据）
**Identification**: **Augmented Synthetic Control (Ben-Michael et al. 2021)** for direct effect + **causal mediation (Imai 2010)** through text channel + **DSL (Egami 2023)** for text measurement correction
**Data**: Reddit + DSIRE + AFDC/IHS + ACS + `augsynth` R包 + `dsl` R包
**Closest work**: 原 Idea 8 仅做 discourse-as-outcome；本版增加真实 EV 注册 outcome 和中介分解。EV 政策因果推断现有研究都用 registration/sales 数据，**从未纳入在线话语作为中介渠道**。
**Fatal threats**:
  1. State-quarter 样本小（~1,800）→ 用 continuous treatment DiD (Callaway et al. 2024/2025) 作为 robustness
  2. EV 注册数据部分州不公开 → Atlas EV Hub + DOE/AFDC 可补充
**Novelty vs banlist**: 是 ASCM + mediation（非 DiD + sentiment-outcome）；问题是 EV 政策（非拥堵定价/地铁）；outcome 是真实注册量；完全不同。
**Methodological contribution**: 首次 ASCM + 因果中介 + DSL 在交通政策研究中的三重结合。
**Venue fit**: TR Part D（环境/能源交通核心期刊）/ Energy Policy / Transport Policy
**10-week feasibility**: ★★★★☆

---

## 修订排名（Round 2, 用户偏好 Idea 3/8/9/12 + 补充 13-16, 聚焦 TR-A/D）

| # | Idea | Novelty | Feasibility | Identification | Importance | **Score** | Venue |
|---|---|---|---|---|---|---|---|
| 🥇 13 | 票价调整 × Reddit 中介 × NTD 客流 | 9.0 | 8.5 | 9.0 | 9.5 | **9.00** | TR-A |
| 🥈 3 | Fear-of-Transit text-as-confounder | 9.0 | 8.0 | 9.0 | 9.0 | **8.75** | TR-A |
| 🥉 9 | DST RDD × Reddit + FARS 双 outcome | 8.5 | 9.5 | 9.0 | 8.0 | **8.75** | TR-A |
| 4 | 14 | Transit safety nowcast | 8.5 | 8.0 | 8.5 | 9.0 | **8.50** | TR-A/F |
| 5 | 15 | Bike-share staggered DiD + HTE | 8.0 | 8.0 | 8.5 | 8.5 | **8.25** | TR-A |
| 6 | 16 | EV ASCM + mediation (Idea 8 进化版) | 8.5 | 7.5 | 8.5 | 8.5 | **8.25** | TR-D |
| 7 | 8 | EV ASCM discourse only (原版) | 8.0 | 8.5 | 7.5 | 7.5 | **7.88** | TR-D |
| 8 | 12 | Silent Commuters methodology | 7.0 | 9.0 | 7.5 | 7.5 | **7.75** | methodology |

---

## 🏆 Top 5 Finalists（待 Phase 3 novelty-check）

### 🥇 Idea 13 — 票价调整 × Reddit 话语中介 × NTD 实际客流
- **核心卖点**: 首次在交通领域做 "policy → online discourse → actual ridership" 因果中介分解；使用前沿 DSL 校正文本测量误差
- **TR-A 适配**: 完美匹配——政策评估 + 真实行为 outcome + 多城面板
- **风险**: Reddit 用户 ≠ transit riders（需要 sensitivity analysis）

### 🥈 Idea 3 — Fear-of-Transit Text-as-Confounder
- **核心卖点**: 解决交通研究长期忽视的 "fear-of-crime" 遗漏变量问题；首次用 DML + text proxy 做 bias correction
- **TR-A 适配**: 直接改进 transit ridership 弹性估计，对政策制定有直接意义
- **风险**: bias 可能小（null result 仍可发但影响力降低）

### 🥉 Idea 9 — DST as Fuzzy RDD
- **核心卖点**: 识别最干净（时间 RDD，外生）；双 outcome（Reddit + FARS）弹性比率验证
- **TR-A 适配**: 安全研究 + 创新方法
- **风险**: 被视为 incremental（DST 研究太多），需要强调 dual outcome 和 nowcast 贡献

### Idea 14 — Transit Safety Nowcast
- **核心卖点**: 若 nowcast 成立，直接可被 transit agency 使用——实用价值极高
- **TR-A/F 适配**: 安全+信息系统
- **风险**: Reddit 安全帖子量可能不足

### Idea 15 — Bike-share HTE
- **核心卖点**: 首次 Callaway-Sant'Anna + causal forest HTE 在交通社交媒体
- **TR-A 适配**: 出行行为 + 基建政策
- **风险**: 数据整合量大

---

---

## Phase 3 Results: Novelty Verification (ALL CONFIRMED NOVEL)

| Idea | Verdict | Closest Work | Differentiation |
|---|---|---|---|
| **9: DST RDD** | ✅ CONFIRMED NOVEL | Smith 2016 (AEJ:Applied) DST+FARS RDD | 仅 crash outcome；无 Reddit 联合分析、无弹性比率 |
| **3: Fear-of-Transit** | ✅ CONFIRMED NOVEL | Veitch 2020 text-as-confounder（非交通）| 无人用文本做交通领域 confounder |
| **13: 票价中介** | ✅ CONFIRMED NOVEL | Aarstad 2025 交通中介（中介是 traffic volume）| 无人用社交媒体话语作因果中介 |
| **14: Safety nowcast** | ✅ CONFIRMED NOVEL | Wang 2019 Twitter-crime 相关性 | 非因果、非 transit-specific |

## Phase 4 Results: GPT-5.4 External Review

| Idea | Novelty | Identification | Data | Importance | **Overall** |
|---|---|---|---|---|---|
| **9: DST RDD** | 7 | **7** | 4→8* | 6 | **6→7*** |
| **13: 票价中介** | **8** | 4 | 6 | 7 | **5** |
| **3: Fear-of-Transit** | 6 | 3 | 5 | 7 | **4** |
| **14: Safety nowcast** | 5 | 2 | 5 | 6 | **3** |

*修复后评分：用 NYC/Chicago/LA OpenData 全量 police-reported crashes 替代 FARS（数据量提升 100×+）

**核心诊断**: "4 个里只有 Idea 9 有清晰的外生性锚点，且最容易在 2 周内做 go/no-go。"

## 🏆 Final Decision: Idea 9 — DST RDD (Refined)

**Title**: "Spring Forward, Speak Up: A Regression Discontinuity Analysis of Daylight Saving Time Transitions on Commute-Related Social Media Discourse and Traffic Crashes"

**Target Venue**: Accident Analysis & Prevention (AAP, IF 6.4)

**Key Refinements (per reviewer feedback)**:
1. ~~FARS 致命事故~~ → **NYC/Chicago/LA/Seattle/Boston/Denver OpenData 全量 police-reported crashes**（10-100× 更多事件）
2. 叙事重构：~~"Reddit validates crash nowcast"~~ → **"DST quasi-experiment tests whether social media commute complaints respond to exogenous commuting-risk shocks"**
3. 新增 SUR 框架正式比较 discourse vs crash response magnitudes

**Detailed proposal**: `refine-logs/FINAL_PROPOSAL.md`
**Experiment plan**: `refine-logs/EXPERIMENT_PLAN.md`

## Backup Ideas (if Idea 9 fails Go/No-Go at Week 2-3)

1. **Idea 13** (revised): Staggered event study on fare changes + discourse as plausible channel evidence (NOT formal mediation)
2. **Idea 3** (revised): Event-study-based text-as-confounder for specific transit events (NOT cross-sectional MSA-year)

## Eliminated Ideas

| Idea | Phase | Reason |
|---|---|---|
| 1: API Blackout | Phase 2 Round 2 | 用户偏好交通核心主题 |
| 2: NIMBY IV | Phase 2 | 10 周数据整合不够 |
| 4: Chapo Ban Wave | Phase 2 | 政治污染风险，与交通联系间接 |
| 5: GTFS IV + HTE | Phase 2 Round 2 | 未进入用户 top 4 |
| 6: Spatial DiD | Phase 2 | OSM + bike budget 采集过长 |
| 7: Viral Crash Event Study | Phase 2 Round 2 | 未进入用户 top 4 |
| 8: EV ASCM discourse | Phase 2 | 被 Idea 16 取代 |
| 10: NIMBY survival | Phase 2 | 项目数据采集难度 |
| 11: Cross-Platform | Phase 2 Round 2 | 未进入用户 top 4 |
| 12: Silent Commuters | Phase 2 | 本质是 paper_2 critique |
| 15: Bike-share HTE | Phase 4 data audit | **GBFS 无历史数据标准化** |
| 16: EV ASCM+mediation | Phase 4 review | 样本小 + mediation 假设过强 |
| 14: Safety nowcast | Phase 4 review | IV 排除限制不成立 (score 3/10) |
| 3: Fear-of-Transit | Phase 4 review | 识别不够硬 (score 4/10) |

## Next Steps

- [x] Phase 1: Literature survey ✅
- [x] Phase 2: Idea generation (16 ideas) ✅
- [x] Phase 3: Novelty verification (4/4 novel) ✅
- [x] Phase 4: External review (GPT-5.4) ✅
- [x] Phase 4.5: Method refinement + experiment plan ✅
- [x] Phase 5: Final IDEA_REPORT.md ✅
- [ ] **Week 1**: Download Reddit subs + crash data → `scripts/01_parse_reddit.py`
- [ ] **Week 2**: Build panel + Go/No-Go check
- [ ] **Week 3-10**: Execute per `refine-logs/EXPERIMENT_PLAN.md`
