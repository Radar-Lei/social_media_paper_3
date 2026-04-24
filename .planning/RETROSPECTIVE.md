# Retrospective

## v1.0 Paper 3 降AI处理 — shipped 2026-04-24

### What Was Built

- **Humanizer 脚本** (`scripts/29_humanizer.py`): 解析 LaTeX 论文，通过 BunnyScholar Humanizer API 处理正文文本以降低 AI 检测分数，使用 number-only bracket placeholder 系统保护 LaTeX 命令，处理后直接覆盖 main.tex
- **编译验证**: latexmk 编译处理后的 main.tex 生成 17 页 PDF，零错误零警告，布局、引用、公式均正确
- **全局可复用 Skill** (`~/.claude/skills/humanizer/SKILL.md`): 7 步工作流文档，可应用于其他 LaTeX 论文的降AI处理

### What Worked

- **Number-only bracket placeholders** (`[101]`, `[102]`, ...): API 可靠保留纯数字 placeholder，还原率 100%，0 个残留 placeholder
- **Sentence-based chunking**: 按完整句子分块，每块不超过 500 字符，避免句子被截断导致语义损失
- **402 graceful stop**: 遇到余额不足时优雅停止并保存已处理内容，不丢失进度
- **personalTerms 白名单**: 覆盖所有领域术语（DST、difference-in-differences、regression discontinuity 等），API 未篡改任何专业词汇

### What Was Inefficient

- **初始 placeholder 方案 (XPHX_ 前缀) 需要重新设计**: 最初使用 `XPHX_001` 形式的 placeholder，但 API 会将其 lowercase 为 `xphx_001`，导致还原失败。不得不重新设计为 number-only bracket `[101]` 方案，浪费了一轮 API 调用的费用和时间

### Key Lessons

1. **API 可能 lowercase/修改文本 token**: 不要假设 API 会原样保留任意文本标记，使用纯数字是最安全的选择
2. **使用纯数字 placeholder**: `[101]` 形式比 `XPHX_001` 更可靠，因为数字不受大小写转换影响
3. **X-API-Key header 而非 JSON body**: BunnyScholar API 的认证方式是 HTTP header (`X-API-Key`)，不是请求体中的 `apiKey` 字段，文档未明确说明
4. **分块边界很重要**: 按句子边界分块而非固定长度截断，可以避免 API 改写时破坏跨块句子的连贯性
