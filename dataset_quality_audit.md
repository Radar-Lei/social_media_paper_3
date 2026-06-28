# 数据集质量审计报告

**审计日期:** 2026-04-03
**目的:** 评估可用于社交媒体+交通/城市研究因果推断的关键数据集的实际可下载性与数据质量

---

## 关键发现摘要

| # | 数据集 | 可下载? | 格式 | 需要hydrate? | 因果推断潜力 |
|---|--------|---------|------|-------------|-------------|
| 1 | TSGI (MIT/Harvard) | ✅ 是 | CSV | ❌ 不需要 | ⭐⭐⭐⭐⭐ |
| 2 | Harvard Dataverse COVID交通 | ⚠️ 可能仅tweet IDs | 待确认 | ⚠️ 可能需要 | ⭐⭐ |
| 3 | UNT Geo-Tagged Twitter | ⚠️ 仅tweet IDs | JSON(IDs) | ✅ 需要(不可行) | ⭐ |
| 4a | Mendeley交通标签推文 | ✅ 是 | CSV | ❌ 含原文 | ⭐⭐⭐ |
| 4b | Mendeley波哥大交通事故 | ✅ 是 | CSV | ❌ 含原文 | ⭐⭐⭐ |
| 5 | Zenodo 10城市COVID推文 | ⚠️ 需确认 | JSON | ⚠️ 部分元数据 | ⭐⭐⭐ |
| 6 | Figshare事件数据集 | ⚠️ 仅tweet IDs | CSV(IDs) | ✅ 需要(不可行) | ⭐ |
| 7 | CrisisLex | ⚠️ 主要是tweet IDs | CSV | ✅ 大部分需要 | ⭐⭐ |
| 8 | Foursquare (杨丁奇) | ✅ 是 | TSV/CSV | ❌ 不需要 | ⭐⭐⭐⭐ |

---

## 1. TSGI (Twitter Sentiment Geographical Index)

**来源:** MIT Sustainable Urbanization Lab + Harvard CGA
**URL:** https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/3IL00Q
**论文:** Chai et al., Nature Scientific Data 10, 684 (2023)

### 可下载性: ✅ 可直接下载（Harvard Dataverse，无需特殊注册）

### 数据详情
- **格式:** CSV文件
- **粒度:** 每日 (daily) + 多层地理（国家/州省/县市，admin-2级别）
- **时间覆盖:** 2012年至今，每月更新
- **地理覆盖:** 全球164个国家
- **数据规模:** 基于43亿条地理标记推文
- **关键字段:**
  - 日期
  - 地理区域（多级行政区划）
  - 情感指数（BERT多语言模型的正面情绪概率分值）
  - 推文数量汇总

### 方法论
使用BERT多语言情感分类模型，对Harvard CGA的全球地理标记Twitter存档（100亿条帖子）进行情感打分，然后聚合到多个行政级别的每日数据。

### 因果推断潜力: ⭐⭐⭐⭐⭐ 极高

**这是本次审计中最有价值的数据集。** 原因：
- **不需要hydrate**：已经是处理好的聚合指数
- **日频率 + 县级粒度**：非常适合面板数据因果推断（DID、事件研究、RDD）
- **全球覆盖 + 长时间序列**：可构建丰富的处理/控制组
- **可行的研究设计示例：**
  - Treatment: 交通基础设施开通（地铁线路、高速公路）→ 区域情感变化
  - Treatment: 极端天气/自然灾害 → 交通中断 → 情感DID
  - Treatment: 交通政策变化（限行、拥堵费）→ 区域公众情绪反应
  - 工具变量: 天气冲击 → 交通中断 → 情感
- **可与其他面板数据合并:** 交通流量、空气质量、事故统计、通勤数据等

---

## 2. Harvard Dataverse COVID-19 Twitter Transportation Data

**来源:** Harvard Dataverse
**URL:** https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/LJWIGZ
**标题:** "A Review of Models for Hydrating Large-scale Twitter Data of COVID-19-related Tweets for Transportation Research"

### 可下载性: ⚠️ 需进一步确认

### 数据详情
- **发布日期:** 2020年4月24日
- **内容:** 该数据集是关于COVID-19相关推文用于交通研究的水化(hydration)模型综述的配套数据
- **本质:** 这更多是一个方法论综述数据集，提供处理过的数据框以促进交通研究
- **格式:** 数据框（具体格式需登录Dataverse确认）

### 因果推断潜力: ⭐⭐ 中低
- 数据集本身更多是方法论导向而非直接可用的分析数据
- 如果包含tweet IDs，则面临hydration不可行问题
- COVID-19时期的交通推文时间窗口较窄

---

## 3. UNT Geo-Tagged Twitter Dataset

**来源:** University of North Texas, Yunhe Feng
**API:** https://sigspatial.yunhefeng.me
**GitHub:** https://github.com/ResponsibleAILab/unt-geotweet-api

### 可下载性: ⚠️ API看似在线，但仅返回tweet IDs

### 数据详情
- **规模:** 9580万条地理标记推文，247个国家
- **时间覆盖:** 2012年1月 - 2021年12月（10年）
- **原始数据:** 57.18TB（使用480核集群处理）
- **查询方式:** 三个API端点：
  1. 按推文文本地点查询
  2. 按用户主页地点查询
  3. 按坐标距离查询
- **过滤参数:** 日期范围、语言
- **无法按主题/话题查询**

### 致命问题
- **仅提供tweet IDs**（遵守Twitter TOS）
- 完整推文内容需要通过Twitter API hydrate
- 当前Twitter/X API学术免费通道已关闭
- hydrate基本不可行（Basic API $200/月，限额极低）

### 因果推断潜力: ⭐ 极低（因hydration障碍）
- 数据集设计优秀但实际不可用
- 除非有机构级Twitter/X数据访问权限

---

## 4a. Mendeley Traffic Tweet Dataset (交通标签推文)

**来源:** Mendeley Data, Sina Dabiri (Virginia Tech)
**URL:** https://data.mendeley.com/datasets/c3xvj5snvv/1
**DOI:** 10.17632/c3xvj5snvv.1

### 可下载性: ✅ 免费直接下载（CC BY 4.0）

### 数据详情
- **格式:** CSV文件
- **关键字段:** 推文类别编号、推文ID、推文原文
- **分类体系:**
  - Class 0: 非交通 (Non-Traffic, NT)
  - Class 1: 交通事件 (Traffic Incident, TI) — 事故、维修、道路封闭等
  - Class 2: 交通状况与信息 (Traffic Conditions and Information, TCI) — 拥堵、延误等
- **数据版本:** 2类版本 + 3类版本，各含训练集和测试集
- **发布日期:** 2018年3月

### 因果推断潜力: ⭐⭐⭐ 中等
- **包含推文原文** — 不需要hydrate！
- 可作为交通事件检测模型的训练数据
- 限制：缺乏地理信息和时间戳（需通过tweet ID获取，可能不可行）
- 适合作为分类器训练集，用于对其他数据集进行交通事件标注

---

## 4b. Mendeley Bogota Traffic Accidents Dataset (波哥大交通事故)

**来源:** Mendeley Data
**URL:** https://data.mendeley.com/datasets/c2r6tk9hbg/1

### 可下载性: ✅ 免费直接下载（CC BY 4.0）

### 数据详情
- **规模:** 4,538,305条西班牙语推文
- **时间覆盖:** 2018年10月 - 2019年7月
- **地理范围:** 哥伦比亚波哥大
- **内容:** 通过交通事故关键词和交通警察/运输公司/当地政府信息采集
- **标注样本:** 9,640条人工标注记录（识别真正相关的事故信息）
- **预处理:** 去重、去停用词、词形还原、词干提取

### 因果推断潜力: ⭐⭐⭐ 中等
- **含推文原文** — 不需要hydrate
- 大规模 + 单城市 → 城市内因果分析可行
- 限制：仅波哥大、西班牙语、时间窗口较短（~9个月）
- 适合研究：交通事故推文与实际事故数据的对比、交通安全干预效果评估

---

## 5. North American 10 Cities COVID Tweets (Zenodo)

**来源:** Zenodo
**URL:** https://zenodo.org/records/4434972
**DOI:** 10.5281/zenodo.4434972

### 可下载性: ⚠️ Zenodo连接异常（ECONNREFUSED），但数据集应仍存在

### 数据详情
- **格式:** 10个JSON文件（每城市一个）
- **时间覆盖:** 2020年3月20日 - 2020年12月1日（255天）
- **地理覆盖:** 北美10个最大都市区
- **关键字段:**
  - 地理元数据（地理标记 + 反向地理编码）
  - 情感得分（来自GeoCOV19Tweets数据集）
  - 提取的hashtag
- **许可:** CC BY 4.0

### 因果推断潜力: ⭐⭐⭐ 中等
- **已包含情感得分和hashtag** — 部分可直接使用，不完全依赖hydration
- 255天的日度面板 + 10个城市 → 可构建DID
- 适合研究：COVID封锁措施 → 交通行为变化 → 公众情绪
- 限制：仅COVID时期、10个城市

---

## 6. Figshare Twitter Event Datasets (2012-2016)

**来源:** Figshare, Arkaitz Zubiaga
**URL:** https://figshare.com/articles/dataset/5100460
**DOI:** 10.6084/m9.figshare.5100460

### 可下载性: ⚠️ 仅tweet IDs

### 数据详情
- **规模:** 1.47亿条推文，30个事件
- **时间覆盖:** 2012年3月 - 2016年3月
- **大小:** ~880 MB
- **涵盖事件（部分）:**
  - Superbowl 2012, SXSW 2012, Euro 2012
  - Mexican Election 2012
  - **Hurricane Sandy 2012** ← 交通相关
  - Obama & Romney 2012, US Election 2012
  - **Boston Marathon Bombing 2013** ← 交通相关
  - St. Patrick's Day 2014
  - **Gaza Under Attack 2014**
  - **Ebola Outbreak 2014** ← 公共卫生危机
  - 等30个事件

### 因果推断潜力: ⭐ 极低（仅tweet IDs，hydration不可行）
- 包含飓风Sandy等交通中断事件，本可非常有价值
- 但仅有tweet IDs，无法获取实际内容
- 研究已表明随时间推移删除率很高（数据集持久性论文）

---

## 7. CrisisLex Datasets

**来源:** CrisisLex (多机构合作)
**URL:** https://crisislex.org/data-collections.html

### 可下载性: ⚠️ 部分可下载（GitHub托管），但多数为tweet IDs

### 数据集列表
| 数据集 | 规模 | 内容 | 格式 |
|--------|------|------|------|
| CrisisLexT26 | ~25万推文，26个危机 | 标注了信息性、类型、来源 | CSV+JSON |
| CrisisLexT6 | ~6万推文，6个事件 | 相关性标注 | CSV |
| SandyHurricaneGeoT1 | 650万地理标记推文 | 飓风Sandy | CSV |
| BlackLivesMatterU/T1 | 354万推文 | BLM运动 | CSV |
| ClimateCovE350 | ~350个气候事件 | 相关性+新闻价值标注 | CSV+TXT |
| ChileEarthquakeT1 | ~2100条西班牙语推文 | 2010地震 | CSV |
| SoSItalyT4 | ~5600条推文 | 4个意大利灾害 | CSV |

### 关键问题
- **大部分数据集仅包含tweet IDs**
- 少数包含标注信息（如相关性、信息类型标签）
- SandyHurricaneGeoT1（650万地理标记推文）可能包含一些元数据
- GitHub链接年代久远，部分可能已失效

### 因果推断潜力: ⭐⭐ 低-中
- CrisisLexT26/T6的标注可用于训练危机检测分类器
- SandyHurricaneGeoT1如果包含元数据（时间戳+坐标），则有面板数据潜力
- 多数受hydration限制

---

## 8. Foursquare Dataset (杨丁奇)

**来源:** Dingqi Yang
**URL:** https://sites.google.com/site/yangdingqi/home/foursquare-dataset

### 可下载性: ✅ 可下载（Google Drive链接）

### 数据集列表

| 数据集 | 城市 | 时间 | 规模 | 关键字段 |
|--------|------|------|------|----------|
| NYC Restaurant | 纽约 | 2011.10-2012.02 | 27,149签到 | 签到、小贴士、标签 |
| NYC & Tokyo | 纽约+东京 | 2012.04-2013.02 | 80万签到 | 时间戳、GPS、场所类别 |
| **Global-scale** | **415城市/77国** | **2012.04-2013.09** | **3330万签到** | 时间戳、GPS、场所类别 |
| User Profile | 纽约+东京 | - | 3万用户 | 性别、关注数 |
| **Global + Social** | **全球** | **2012.04-2014.01** | **9000万签到** | 签到+社交网络 |

### 因果推断潜力: ⭐⭐⭐⭐ 高

- **完整数据，无需hydrate**
- **全球规模（415城市）** + 精确GPS坐标 + 场所类别 + 时间戳
- **社交网络数据** → 可研究信息扩散/社交影响
- **适合研究设计：**
  - 新交通设施开通 → 周边签到模式变化（RDD/DID）
  - 城市活力/出行模式 → 场所类别签到的时空变化
  - 社交网络 → 出行行为的同伴效应
  - 城市功能区识别 → 交通需求预测
- **限制：** 时间覆盖较旧（2012-2014），Foursquare用户可能有选择性偏差

---

## 综合推荐

### 🏆 Tier 1: 立即可用，高因果推断价值

1. **TSGI** — 最佳选择。日频率×县级粒度×全球覆盖×长时间序列的情感面板数据。无需hydrate。可与任何交通/城市面板数据合并进行DID/事件研究。
2. **Foursquare Global** — 精确时空签到数据，可直接用于分析出行模式变化。数据完整无需hydrate。

### 🥈 Tier 2: 可用但有限制

3. **Mendeley交通标签推文 (4a)** — 含原文，可训练交通事件分类器
4. **Mendeley波哥大 (4b)** — 含原文，单城市深度分析
5. **Zenodo 10城市 (5)** — 含情感得分+hashtag，COVID时期面板

### ⚠️ Tier 3: 受hydration限制，价值大打折扣

6. **UNT Geo-Tagged (3)** — 设计优秀但实际不可用
7. **CrisisLex (7)** — 标注有参考价值，但主体数据不可用
8. **Harvard Dataverse COVID交通 (2)** — 偏方法论导向
9. **Figshare事件数据 (6)** — 仅tweet IDs

---

## 关于Tweet ID Hydration的重要说明

**当前现实（2025-2026年）：**
- Twitter/X学术免费API已于2023年关闭
- 免费tier仅支持写入，无法读取推文
- Basic tier $200/月，读取限额极低
- Enterprise tier $42,000/月
- 第三方API（如TwitterAPI.io）~$0.15/千条，但存在TOS风险
- **结论：任何"仅tweet IDs"的数据集对于学术研究而言实际不可用**

**建议策略：**
1. 优先使用已包含处理结果的数据集（TSGI、Foursquare）
2. 优先使用包含推文原文的数据集（Mendeley系列）
3. 将不可hydrate的数据集的标注部分用于训练目的
4. 考虑其他平台数据源（Reddit、Mastodon等开放平台）

---

## 推荐的因果推断研究设计

### 设计1: TSGI + 交通基础设施事件
- **数据:** TSGI县级日度情感 + 交通设施开通日期
- **方法:** Staggered DID / Event Study
- **Treatment:** 新地铁线路/高速公路开通
- **Outcome:** 区域日度情感指数变化
- **优势:** 干净的面板结构，多个处理时点，可检验平行趋势

### 设计2: Foursquare + 城市交通政策
- **数据:** Foursquare全球签到 + 城市交通政策变化
- **方法:** DID / Synthetic Control
- **Treatment:** 交通管制/基础设施变化
- **Outcome:** 签到模式（频率、时间分布、场所类别）
- **优势:** 精确GPS+时间戳，可精细度量行为变化

### 设计3: TSGI + 极端天气/自然灾害
- **数据:** TSGI + 气象数据 + 交通中断记录
- **方法:** IV / Fuzzy RDD
- **Treatment:** 极端天气冲击 → 交通中断
- **Outcome:** 受影响区域情感变化
- **优势:** 天气冲击是良好的外生变异来源
