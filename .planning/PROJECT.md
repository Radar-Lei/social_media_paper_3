# Paper 3 降AI处理

## What This Is

使用 BunnyScholar Humanizer API 对学术论文（DST与交通事故的 difference-in-differences 研究）进行降AI处理，降低AI检测分数，然后重新编译PDF。最终创建一个全局可复用的 humanizer skill。

## Core Value

论文正文经过 API 处理后，AI 检测分数显著降低，同时保留所有学术内容（公式、引用、统计数字、LaTeX 结构）的完整性和正确性。

## Requirements

### Validated

- [x] 编写 Node.js 脚本解析 LaTeX 文件，提取正文文本 *(Phase 1)*
- [x] 通过 BunnyScholar Humanizer API (isUltra=true) 处理所有正文 *(Phase 1)*
- [x] 构建 personalTerms 术语白名单保护领域专业术语 *(Phase 1)*
- [x] 保留所有 LaTeX 内联命令（citations, math, refs）使用 placeholder 机制 *(Phase 1)*
- [x] 按完整句子/段落分块，每块 ≤500 字符，不截断 *(Phase 1)*
- [x] 处理范围：Abstract 到 Conclusion 全部正文 + enumerate 列表项 + 后记部分 *(Phase 1)*
- [x] 跳过：表格、图表、公式环境、highlights、keywords、bibliography *(Phase 1)*
- [x] 处理完成后直接覆盖 main.tex *(Phase 1)*
- [x] 自动编译 PDF (latexmk) *(Phase 2)*
- [x] PDF 输出与原论文格式一致 *(Phase 2)*
- [x] 创建全局可复用的 humanizer skill (/skill-creator) *(Phase 3)*

### Active

*(No active requirements — all requirements validated)*

### Out of Scope

- 图表标题 (caption) 的降AI处理 — 短文本且高度技术性，处理收益低
- 修改论文学术内容或结论 — 仅改写措辞，不改变含义
- 手动逐段审查 — 直接覆盖，信任 API 输出质量

## Context

- 论文位于 `/Users/leida/Cline/social_media_paper_3/paper/main.tex`，约 770 行 LaTeX
- 使用 Elsevier cas-dc 模板 (cas-model2-names 引用样式)
- BunnyScholar API Key 存储在 Obsidian vault 的 API.md 中: `sk-xKAzvYLuB3-JLjuXKcQNn4kbT4Eivvdu`
- API 端点: `POST https://bunnyscholar.cn/api/open/humanizer`
- 英文文本每次请求 ≤500 字符（用户确认），最少 20 字符
- Ultra 模式计费: ¥2/1k 字符
- API 错误码: 429=限频, 402=余额不足

## Constraints

- **API 限制**: 每次请求 20-500 英文字符，需要合理分块和限频
- **LaTeX 完整性**: 所有 LaTeX 命令必须正确保留，编译不能报错
- **术语保护**: personalTerms 必须覆盖所有领域术语，防止 API 篡改专业词汇
- **分块策略**: 不截断句子或段落，按自然语句边界分块

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| 使用 Humanizer 而非 Academic Rewrite | 用户指定，且 Humanizer 专门针对 AI 检测 | ✅ Confirmed (Phase 1) |
| isUltra=true | 用户要求使用强力模式 | ✅ Confirmed (Phase 1) |
| 直接覆盖 main.tex | 用户偏好，减少手动步骤 | ✅ Done (Phase 1) |
| 处理后创建全局 skill | 用户希望复用此工作流 | ✅ Done (Phase 3) |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-24 after Phase 3 completion (milestone complete)*
