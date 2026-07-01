# CLAUDE.md / .cursorrules 资源参考

## GitHub 开源项目

### Anbeeld/AGENTS.md (★114)

https://github.com/Anbeeld/AGENTS.md

**核心贡献**：全局智能体指令模板，每条规则来自"观察 AI 常见错误 → 验证 → 收紧规则"的迭代。

**关键设计**：
- **优先级系统**：1.正确性 2.证据 3.安全 4.最小改动 5.一致性 6.性能 — 规则冲突时按此降序
- **证据驱动**：修改前读文件追踪执行路径，不自作主张
- **2+ 子代理规则**：要么不派子代理，要么同时派 ≥2 个。单子代理 = 串行，浪费
- **边界规则**：不伪造路径/commit/API/测试结果、不把验证变弱、不暴露密钥
- **回复格式**：直接回答，不客套、不复述需求

### TheDecipherist/claude-code-mastery (★514)

https://github.com/TheDecipherist/claude-code-mastery

**核心贡献**：CLAUDE.md 完整指南 + 模板 + Hooks + Skills。

**关键内容**：
- **全局模板** (`templates/global-claude.md`)：身份/账号安全、禁止规则、脚手架标准、框架规则、质量门禁、MCP 推荐
- **项目模板** (`templates/project-claude.md`)：概述/技术栈/命令/架构/环境变量/测试/部署
- **Hooks 体系**：CLAUDE.md 是指南（可被覆盖），Hooks 是强制执行
  - `block-secrets.py` — 阻止读写 .env/凭证文件
  - `block-dangerous-commands.sh` — 阻止 rm -rf 等危险命令
  - Hook exit code: 0=允许, 1=报错, 2=阻止并回传 stderr
- **Skills 模式**：渐进式加载，只加载名称/描述，用时才展开内容

### caliber-ai-org/ai-setup (★1.1k)

https://github.com/caliber-ai-org/ai-setup

**核心贡献**：一键同步 AI 配置的工具包（CLAUDE.md、.cursorrules、MCP 配置），支持多工具（Claude Code、Cursor、Codex）。

---

## 官方文档

### Claude Code 配置说明

https://code.claude.com/docs

文件位置与生效范围：
- `./CLAUDE.md` — 项目级（项目根目录）
- `~/.claude/CLAUDE.md` — 全局（所有项目生效）
- 项目级优先于全局

### Cursor Rules

- `.cursorrules` — 项目根目录
- `~/.cursorrules` — 全局
- Cursor 设置 → Rules — 推荐方式，支持 Include/Exclude 文件路径匹配

---

## CLAUDE.md 核心原则

1. **防幻觉** — 不伪造路径/文件/API，不确定的明确说明
2. **工作流** — 先读文件再改、最小改动、验证后提交
3. **优先级** — 规则冲突时有决策依据
4. **安全** — 禁止危险操作、禁止密钥硬编码
5. **代码风格** — 函数 ≤50 行、类型注解、不吞错误
6. **确认机制** — 歧义先问，不自行假设
7. **节省 Token** — 直接回答，不客套、不复述需求

> 全局规则与项目规则冲突时，项目级优先。
