# Requirements: Paper 3 降AI处理

**Defined:** 2026-04-24
**Core Value:** 论文正文经过 API 处理后 AI 检测分数显著降低，同时保留所有学术内容的完整性和正确性。

## v1 Requirements

### LaTeX 解析

- [x] **PARSE-01**: 脚本能正确解析 LaTeX 文件，识别正文段落 vs 结构命令
- [x] **PARSE-02**: 跳过 table/figure/equation/highlights/keywords/bibliography 环境
- [x] **PARSE-03**: 提取 \citet/\citep/\cite 引用命令并用 placeholder 替换
- [x] **PARSE-04**: 提取 $...$ 内联数学并用 placeholder 替换
- [x] **PARSE-05**: 提取 \ref/\eqref 交叉引用并用 placeholder 替换
- [x] **PARSE-06**: 处理 enumerate 列表项中的 \item 后文本

### API 集成

- [x] **API-01**: 使用 BunnyScholar Humanizer API (isUltra=true, language=en)
- [x] **API-02**: 按完整句子分块，每块 ≤500 字符，不截断句子或段落
- [x] **API-03**: 构建 personalTerms 白名单覆盖所有领域术语
- [x] **API-04**: placeholder 加入 personalTerms 确保 API 不篡改
- [x] **API-05**: 限频处理（请求间 2s 延迟），429 错误时等待重试
- [x] **API-06**: 402 余额不足时优雅停止并保存已处理内容

### 重建与输出

- [x] **OUT-01**: 处理后正确还原所有 LaTeX placeholder 为原始命令
- [x] **OUT-02**: 直接覆盖 main.tex（不生成新文件）
- [x] **OUT-03**: 输出文件能通过 latexmk 编译无错误

### 编译

- [x] **BUILD-01**: 处理完成后自动调用 latexmk 编译 PDF
- [x] **BUILD-02**: PDF 输出与原论文格式一致

### Skill 创建

- [x] **SKILL-01**: 使用 /skill-creator 创建全局可复用的 humanizer skill

## v2 Requirements

### 增强功能

- **ENH-01**: 支持批量处理多个 .tex 文件
- **ENH-02**: 支持中文论文 (language=zh_CN)
- **ENH-03**: 处理前后 AI 检测分数对比报告

## Out of Scope

| Feature | Reason |
|---------|--------|
| 图表标题 (caption) 降AI | 短文本且高度技术性，处理收益低 |
| 修改论文学术内容或结论 | 仅改写措辞，不改变含义 |
| 手动逐段审查 | 直接覆盖，信任 API 输出质量 |
| Academic Rewrite 端点 | 用户指定使用 Humanizer 端点 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| PARSE-01 | Phase 1 | Complete |
| PARSE-02 | Phase 1 | Complete |
| PARSE-03 | Phase 1 | Complete |
| PARSE-04 | Phase 1 | Complete |
| PARSE-05 | Phase 1 | Complete |
| PARSE-06 | Phase 1 | Complete |
| API-01 | Phase 1 | Complete |
| API-02 | Phase 1 | Complete |
| API-03 | Phase 1 | Complete |
| API-04 | Phase 1 | Complete |
| API-05 | Phase 1 | Complete |
| API-06 | Phase 1 | Complete |
| OUT-01 | Phase 1 | Complete |
| OUT-02 | Phase 1 | Complete |
| OUT-03 | Phase 2 | Complete |
| BUILD-01 | Phase 2 | Complete |
| BUILD-02 | Phase 2 | Complete |
| SKILL-01 | Phase 3 | Complete |

**Coverage:**
- v1 requirements: 17 total
- Mapped to phases: 17
- Unmapped: 0 ✓

---
*Requirements defined: 2026-04-24*
*Last updated: 2026-04-24 after initial definition*
