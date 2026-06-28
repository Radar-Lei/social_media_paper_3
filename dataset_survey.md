# 社交媒体数据集调研报告

## 一、awesome-twitter-data 完整数据集清单

来源: https://github.com/shaypal5/awesome-twitter-data (1099 stars)

### A. 推文数据集 (Tweet Datasets)

| # | 数据集名称 | 描述 | 规模 | 可用性 | 与交通/城市研究相关度 |
|---|-----------|------|------|--------|---------------------|
| 1 | **ArchiveTeam Twitter Stream** | 2011-2022年Twitter流存档 | 160亿条 | 可下载 (archive.org) | ★★★ 海量通用数据，可按关键词/地理筛选 |
| 2 | **Chirps** | 新闻相关推文，每日更新 | 900万条 | GitHub可用 | ★ |
| 3 | **COVID-19 Twitter Dataset** | COVID-19讨论推文 | 1亿条 | GitHub可用 | ★★ 可研究疫情对交通的影响 |
| 4 | **Arab Spring Twitter Dataset** | 阿拉伯之春相关推文(仅ID) | 800万条 | 可下载 | ★ |
| 5 | **Cheng-Caverlee-Lee** | 地理定位研究用公开推文 | 500万条 | archive.org可用 | ★★★ 地理标注数据，城市研究 |
| 6 | **Russian Troll Tweets** | FiveThirtyEight发布的俄罗斯水军推文 | 300万条 | GitHub可用 | ☆ |
| 7 | **Lerman Twitter 2010** | 含URL的推文及关注者图谱 | 280万条 | Academic Torrents | ★ |
| 8 | **Twitter_2010 (USC)** | USC研究者发布的通用推文 | 200万条 | ISI网站 | ★ |
| 9 | **MovieTweetings** | 从Twitter收集的电影评分 | 72.5万条 | GitHub可用 | ☆ |
| 10 | **Geotagged COVID-19 Tweets** | 美国各州地理标注COVID推文 | 65万条 | 可下载 | ★★★ 地理标注+疫情，适合因果推断 |
| 11 | **Sanders Sentiment Tweets** | 手工标注情感分类推文 | 5,513条 | GitHub可用 | ☆ |
| 12 | **Elon Musk Tweets** | 马斯克推文合集 | 未标明 | data.world | ☆ |
| 13 | **2015 New Year's Resolutions** | 新年决心相关推文 | 未标明 | data.world | ☆ |
| 14 | **Trump Tweets** | 特朗普推文(2009-2016) | 未标明 | data.world | ☆ |

### B. 推文ID数据集 (Tweet ID Datasets)

| # | 数据集名称 | 描述 | 规模 | 可用性 |
|---|-----------|------|------|--------|
| 15 | **72 Hours of #Gamersgate** | 游戏社区事件推文ID | 31.3万条 | 可用 |
| 16 | **RepLab 2013** | 英西双语推文数据 | 14.2万条 | 可用 |

### C. 标注推文数据集 (Labelled Tweet Datasets)

| # | 数据集名称 | 描述 | 规模 | 与交通/城市研究相关度 |
|---|-----------|------|------|---------------------|
| 17 | **Sentiment140** | 基于表情符号自动标注的情感推文 | 大量 | ★ |
| 18 | **Weather-sentiment** | 天气相关情感标注推文 | 未标明 | ★★★ 天气事件+情感分析 |
| 19 | **Crowdflower Gender Classifier** | 性别分类推文 | 2万条 | ☆ |
| 20 | **Sanders Analytics** | 四主题手工分类推文 | 5,513条 | ☆ |
| 21 | **Geoparse Benchmark** | 四次自然灾害中带位置标注的推文 | 数千条 | ★★★ 灾害+地理定位 |

### D. 用户数据集 (User Datasets)

| # | 数据集名称 | 描述 | 规模 | 可用性 |
|---|-----------|------|------|--------|
| 22 | **Max Planck Twitter** | 社交图谱(用户+关注关系) | 5500万账户, 19.6亿关系, 17.6亿推文 | 可用 |
| 23 | **Twitter Social Graph (KAIST)** | 社交网络拓扑 | 4100万 | 可用 |
| 24 | **ASU Twitter Data** | 综合用户与推文数据 | 1100万 | 可用 |
| 25 | **Tweets Loud and Quiet** | 2013年9-10月用户元数据 | 40万 | GitHub可用 |
| 26 | **Higgs Twitter** | 希格斯玻色子发现事件推文 | 45.6万 | Stanford SNAP可用 |
| 27 | **Twitter NIPS 2012** | 用户圈子/列表及ego网络 | 8.1万 | Academic Torrents |
| 28 | **ego-twitter** | Ego网络图 | 8万节点, 170万边 | Stanford SNAP |
| 29 | **SNAP 2010** | 大规模Twitter网络快照 | 4100万节点, 14亿边 | Stanford SNAP |
| 30 | **soTweet** | 2012年完整社交图谱 | 全网络 | INRIA网站 |

### E. 已失效/不可用数据集 (Lost/Unavailable)

| # | 数据集名称 | 描述 | 规模 |
|---|-----------|------|------|
| 31 | **Twitter Event Detection** | 多事件推文+相关性判断 | 1.2亿条 |
| 32 | **Kwak10www** | 用户画像+社交关系+热门话题 | 4170万画像, 14.7亿关系, 1.06亿推文 |
| 33 | **twitter7** | 2009-2010全部推文的20-30% | 5.8亿条 |
| 34 | **burger2011** | 多语言性别预测推文 | 2.13亿推文, 1850万用户 |
| 35 | **calufa2011** | MySQL格式推文(173GB) | 2亿+推文, 1300万+用户 |
| 36 | **fifa2014** | 2014世界杯推文 | 8.6万条 |

---

## 二、其他GitHub数据集仓库搜索结果

### 灾害/危机相关数据集

#### 1. Natural-Hazards-Twitter-Dataset
- **URL**: https://github.com/Dong-UTIL/Natural-Hazards-Twitter-Dataset (19 stars)
- **覆盖灾害**: 龙卷风(2011)、飓风(Sandy 2012, 2017, Dorian 2019)、暴风雪(2016)、洪水(2013)、冬季风暴(Matthew 2016)、野火(2018)
- **规模**: 49,816条推文
- **格式**: CSV，按事件和年份分类
- **地理范围**: 美国
- **时间跨度**: 2011-2019
- **包含情感标签**
- **相关度**: ★★★★ 自然灾害对城市交通影响的因果推断研究首选

#### 2. CrisisLex数据集集合 (crisislex.org)
- **CrisisLexT26**: 26种危机事件标注推文(2012-2013), 4.6MB, **可下载**
- **CrisisLexT6**: 6种自然/人为灾害标注推文(2012-2013), 3.1MB, **可下载**
- **SandyHurricaneGeoT1**: 飓风Sandy地理标注推文(2012年10-11月), 56.6MB, **可下载** ★★★★★
- **ChileEarthquakeT1**: 智利地震推文(2010), 0.2MB, **可下载**
- **SoSItalyT4**: 意大利4次灾害推文(2009-2014), 0.3MB, **可下载**
- **ClimateCovE350**: 气候事件推文(2013-2014), 48KB, **可下载**
- **EnvironmentalPetitionTweets**: 环保请愿推文(2015年1-4月), **可下载**

#### 3. CrisisNLP数据集集合 (crisisnlp.qcri.org)
- **Twitter Crisis Corpora**: 19种自然/人为灾害推文语料, **可下载**
- **Three Hurricanes**: 2017年三场飓风推文(~64MB), **可下载** ★★★★
- **HumAID**: 19种灾害标注推文(2016-2019), **可下载** ★★★★
- **CrisisBench**: 多灾害基准数据集, **可下载**
- **GeoCoV19**: 5亿+地理标注COVID-19推文(2020), **可下载** ★★★★★
- **CrisisMMD**: 7种自然灾害多模态数据, **可下载**
- **Hurricane Sandy & Joplin**: 飓风Sandy+Joplin龙卷风推文, **可下载**

#### 4. COVID-19相关推文数据集
- **covid19_twitter** (481 stars): https://github.com/thepanacealab/covid19_twitter — 1亿+推文
- **COVID19_Tweets_Dataset** (68 stars): 多语言COVID推文增强数据集
- **weibo-cov** (621 stars): 微博COVID-19数据集(中文社交媒体!)  ★★★★

#### 5. 其他潜在相关数据集
- **VoterFraud2020** (54 stars): 760万推文+2560万转发，政策/政治反应研究
- **Twitter-analytics-mining-public-opinion** (41 stars): Women's March推文分析，含地理空间分析代码
- **smq** (1544 stars): Google BigQuery社交媒体SQL查询集合(含GDELT数据)

---

## 三、与交通/城市研究高度相关的数据集(按推荐优先级排序)

### 第一梯队：直接可用于交通/城市因果推断研究

| 优先级 | 数据集 | 理由 | 因果推断场景 |
|--------|--------|------|-------------|
| ★★★★★ | **GeoCoV19 (CrisisNLP)** | 5亿+地理标注COVID推文; 可研究疫情政策对交通行为的因果效应 | DID: 封城前后交通讨论变化; RDD: 政策实施临界点 |
| ★★★★★ | **SandyHurricaneGeoT1 (CrisisLex)** | 飓风Sandy地理标注推文56.6MB; 特定灾害对城市交通的冲击 | DID: 受灾vs未受灾区域; Event Study: 飓风前后交通讨论 |
| ★★★★★ | **ArchiveTeam Twitter Stream** | 160亿条推文(2011-2022); 可按任意关键词/城市筛选 | 任何自然实验: 政策变化、基础设施开通、灾害事件 |
| ★★★★ | **Natural-Hazards-Twitter-Dataset** | 美国8种灾害49,816条带情感标签推文 | DID: 灾害对不同城市交通情感影响 |
| ★★★★ | **HumAID (CrisisNLP)** | 19种灾害标注推文(2016-2019) | 多灾害类型对比研究 |
| ★★★★ | **Three Hurricanes (CrisisNLP)** | 2017三场飓风推文64MB | 飓风对交通基础设施讨论的影响 |
| ★★★★ | **Geotagged COVID-19 Tweets** | 美国各州地理标注65万条 | 州级疫情政策对交通的因果效应 |
| ★★★★ | **weibo-cov** | 微博COVID数据(中文!) | 中国城市封控对交通的影响(中文数据!) |

### 第二梯队：需要筛选但有价值

| 优先级 | 数据集 | 理由 |
|--------|--------|------|
| ★★★ | **Cheng-Caverlee-Lee** | 500万地理标注推文，可按城市筛选 |
| ★★★ | **Weather-sentiment** | 天气情感推文，可研究天气对出行态度的影响 |
| ★★★ | **Geoparse Benchmark** | 4次灾害地理标注推文 |
| ★★★ | **CrisisLexT26** | 26种危机事件，可筛选交通相关 |
| ★★★ | **COVID-19 Twitter Dataset (Panacea Lab)** | 1亿条，可按交通关键词筛选 |

### 第三梯队：辅助数据集

| 数据集 | 用途 |
|--------|------|
| **Sentiment140** | 通用情感分析基线 |
| **Max Planck / KAIST / SNAP社交图谱** | 信息传播网络分析 |
| **CrisisLex T6** | 灾害推文分类基线 |

---

## 四、具体研究主题匹配

### 1. 交通投诉/讨论
- **直接数据集**: 无专门数据集
- **可行方案**: 从ArchiveTeam Twitter Stream (160亿条)中按关键词(traffic, commute, delay, transit, bus, subway等)筛选
- **替代**: 使用Geotagged COVID推文筛选交通相关内容

### 2. 城市事件(施工、抗议、事故)
- **CrisisLex系列**: 含多种城市危机事件
- **HumAID**: 19种灾害包含基础设施相关
- **可行方案**: ArchiveTeam按事件关键词筛选

### 3. 天气事件及其影响
- **Weather-sentiment**: 直接可用 ★★★★
- **Natural-Hazards-Twitter-Dataset**: 8种天气/灾害类型 ★★★★
- **CrisisLex/CrisisNLP飓风数据**: 多个飓风事件 ★★★★

### 4. 公共交通讨论
- **无专门数据集**
- **可行方案**: ArchiveTeam Stream按transit/bus/subway/metro等关键词筛选

### 5. 城市特定地理标注推文
- **Cheng-Caverlee-Lee**: 500万地理标注推文 ★★★★
- **Geotagged COVID-19 Tweets**: 美国各州标注 ★★★★
- **GeoCoV19**: 5亿+地理标注 ★★★★★
- **SandyHurricaneGeoT1**: Sandy飓风地理标注 ★★★★

### 6. 政策反应
- **COVID-19数据集(多个)**: 研究封控/口罩/疫苗等政策的公众反应 ★★★★
- **VoterFraud2020**: 政治政策反应
- **EnvironmentalPetitionTweets**: 环保政策反应

---

## 五、最佳因果推断研究策略建议

### 策略A: 灾害冲击 → 交通行为变化 (DID/Event Study)
- **数据**: SandyHurricaneGeoT1 + Natural-Hazards-Twitter-Dataset
- **设计**: 受灾城市vs未受灾城市，灾害前后交通相关推文情感/频率变化
- **优势**: 灾害是外生冲击，满足因果推断识别条件

### 策略B: COVID封控政策 → 交通/出行讨论变化 (DID/RDD)
- **数据**: GeoCoV19 (5亿+) 或 Geotagged COVID-19 Tweets
- **设计**: 不同州/城市封控政策实施时间差异作为识别策略
- **优势**: 数据量大，政策变化时点清晰

### 策略C: 天气事件 → 出行情感/行为 (IV/RDD)
- **数据**: Weather-sentiment + ArchiveTeam Stream筛选
- **设计**: 极端天气作为工具变量或断点
- **优势**: 天气完全外生

### 策略D: 基础设施开通/关闭 → 公众反应 (Event Study)
- **数据**: ArchiveTeam Twitter Stream按城市+基础设施关键词筛选
- **设计**: 地铁线路开通、道路封闭等事件前后
- **优势**: 事件时点明确，可做多事件研究
