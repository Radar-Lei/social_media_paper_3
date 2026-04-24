# Roadmap: Paper 3 降AI处理

## Milestones

- ✅ **v1.0 Paper 3 降AI处理** — Phases 1-3 (shipped 2026-04-24)

## Overview

将 LaTeX 论文正文通过 BunnyScholar Humanizer API 处理以降低 AI 检测分数，重新编译 PDF 确认完整性，最后将整个流程封装为全局可复用的 skill。三个阶段依次递进：先构建并运行核心处理脚本，再验证编译输出，最后提取复用模式。

<details><summary>✅ v1.0 (Phases 1-3) — SHIPPED 2026-04-24</summary>

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: 构建并运行 Humanizer 脚本** - 解析 LaTeX、调用 API 处理正文、还原并覆盖 main.tex
- [x] **Phase 2: 编译 PDF 并验证** - 编译处理后的 LaTeX 并确认输出正确
- [x] **Phase 3: 创建可复用 Skill** - 将 humanizer 工作流封装为全局 skill

## Phase Details

### Phase 1: 构建并运行 Humanizer 脚本
**Goal**: 论文正文经 API 处理后写回 main.tex，所有 LaTeX 结构完好无损
**Depends on**: Nothing (first phase)
**Requirements**: PARSE-01, PARSE-02, PARSE-03, PARSE-04, PARSE-05, PARSE-06, API-01, API-02, API-03, API-04, API-05, API-06, OUT-01, OUT-02
**Success Criteria** (what must be TRUE):
  1. 脚本能解析 main.tex 并仅提取 Abstract 到 Conclusion 之间的正文段落（跳过表格、图表、公式等环境）
  2. 所有 citation、inline math、cross-ref 命令在发送 API 前被 placeholder 替换，API 返回后正确还原
  3. 文本按完整句子分块且每块不超过 500 字符，personalTerms 白名单覆盖所有领域术语
  4. 脚本成功运行完成后 main.tex 已被覆盖为处理后的版本
  5. 遇到 429 限频时自动等待重试，遇到 402 余额不足时优雅停止并保存已处理内容
**Plans:** 1 plan

Plans:
- [x] 01-01-PLAN.md — Build and run the complete humanizer script (parse, protect, chunk, API, restore, write-back)

### Phase 2: 编译 PDF 并验证
**Goal**: 处理后的论文能无错误编译为格式正确的 PDF
**Depends on**: Phase 1
**Requirements**: OUT-03, BUILD-01, BUILD-02
**Success Criteria** (what must be TRUE):
  1. latexmk 编译处理后的 main.tex 无错误完成
  2. 生成的 PDF 与原论文格式一致（布局、引用编号、公式渲染均正确）
**Plans:** 1 plan

Plans:
- [x] 02-01-PLAN.md — Compile humanized main.tex with latexmk, fix errors, verify PDF format

### Phase 3: 创建可复用 Skill
**Goal**: humanizer 工作流被封装为全局可复用的 skill，可应用于其他论文
**Depends on**: Phase 2
**Requirements**: SKILL-01
**Success Criteria** (what must be TRUE):
  1. 通过 /skill-creator 成功创建 skill 文件
  2. Skill 描述清晰地记录了输入参数（tex 文件路径、API key、术语列表）和处理流程
**Plans:** 1 plan

Plans:
- [x] 03-01-PLAN.md — Create global reusable humanizer skill at ~/.claude/skills/humanizer/SKILL.md

</details>

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. 构建并运行 Humanizer 脚本 | 1/1 | Complete | 2026-04-24 |
| 2. 编译 PDF 并验证 | 1/1 | Complete | 2026-04-24 |
| 3. 创建可复用 Skill | 1/1 | Complete | 2026-04-24 |
