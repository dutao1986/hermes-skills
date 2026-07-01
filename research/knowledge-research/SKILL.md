---
name: knowledge-research
description: "Research topics from web/GitHub/docs and compile structured knowledge docs into the Obsidian vault."
tags: [research, obsidian, compilation, documentation, knowledge-base]
platforms: [linux, macos, windows]
---

# Knowledge Research & Compilation

## Overview

Research a topic from external sources — GitHub repos, official docs, web articles — and compile the findings into a structured, comprehensive document. The target can be the user's Obsidian vault or an existing document being edited/expanded.

**This is NOT for:**
- Writing implementation plans (use `writing-plans`)
- Quick file reads / note CRUD (use `obsidian`)
- Monitoring RSS feeds (use `blogwatcher`)

---

## Signals — When This Skill Fires

This skill is the right tool when the user says something like:

- "帮我搜一下 XXX 的最佳实践，整理到 ob库"
- "去 GitHub 上找找有没有推荐的 XXX 模板，整理一下"
- "查一下 XXX 的资料，写个详细的方案到 ob库"
- "XXX 怎么做，帮我调研后写入 OB 笔记"
- Any request to "研究/调研/搜索/查找 → 整理 → 写入 Obsidian"

---

## Workflow

### Phase 1: Scoping

Before diving into research, clarify:

1. **What exactly to research?** — If the user's request is vague, ask 1-2 clarifying questions.
2. **How deep?** — Quick survey of top results, or deep dive into specific repos/docs?
3. **Format preference?** — The user typically wants: tables for comparisons, code blocks for examples, clear section headings, and "why this matters" explanations for each recommendation.

Example scope confirmation:

> 用户说："查一下 CLAUDE.md 有什么好的模板"
> 你的理解：调研 GitHub 上高星 CLAUDE.md 模板项目 + 官方文档 → 整理成指南，包含每个建议的好处说明

### Phase 2: Research

Use browser tools and curl to gather information. A thorough research pass:

1. **GitHub** — Search by topic/name on GitHub for repos with substantial stars
2. **Official docs** — Check tool's official documentation site
3. **Validation** — When multiple sources disagree, note which is authoritative
4. **Authoritative sources first** — For domain-specific content (medical codes, government standards, academic references), try the authoritative source directly (WHO, NIH, government portals) before using search engines
5. **Curl for reconnaissance** — Before opening the browser, use curl with a real User-Agent to check if the page is accessible and what content it has. This avoids wasting browser iterations on dead/bot-blocked sites

Typical research targets:
- `github.com/search?q=TOPIC&s=stars` — Find top-starred repos
- Tool documentation sites (e.g. `code.claude.com/docs`, `docs.anthropic.com`)
- Repo-specific READMEs and file contents (raw.githubusercontent.com)
- **Authoritative domain sources** (WHO, CDC, NHC, NIH) — skip Google/Baidu/Bing when you know the authoritative source's URL pattern

**Read raw files from GitHub** (not rendered pages) to get complete content:
```bash
curl -sL "https://raw.githubusercontent.com/USER/REPO/main/FILE.md"
```

**Quick URL check** before opening browser:
```bash
curl -sI "https://potential-source.example.com/page" -H "User-Agent: Mozilla/5.0" | head -10
# Returns HTTP status and content-type — 200 with application/pdf or text/html = good; 403/404/50x = skip
```

### Phase 3: Compile

Structure the document for maximum usefulness in the vault:

**Recommended structure (adapt per topic):**

```markdown
---
tags: [topic1, topic2]
created: YYYY-MM-DD
---

# Title

## Overview
2-3 sentences explaining what this document covers and who it's for.

## 信息来源 (Sources)
Table linking to all sources consulted (GitHub stars, official docs, etc.)

## Core Content (majority of the doc)

### Section 1
- Key findings
- Code examples (with syntax highlighting)
- Tables for comparisons

### Section 2
...

## 注意事项 / Pitfalls
Practical gotchas, things that are easy to get wrong.

## Reference Links
Full URLs to all sources for further reading.
```

**Key formatting conventions for the user's vault:**
- Chinese text, Chinese section headings
- Tables for structured data (tech stack comparisons, feature matrices)
- Code blocks with language annotations
- Tags in frontmatter for discoverability
- Explanatory notes after each recommendation: "> **效果**：why this matters"
- Source citations alongside claims

### Phase 4: Write

Use `write_file` with the resolved vault path:

```python
# Resolve vault path
vault_path = "D:/software/obsidian"  # or from env

# Determine subdirectory: projects/, knowledge/, ideas/, etc.
# Create if needed
write_file(
    path=f"{vault_path}/projects/{filename}.md",
    content=full_document
)
```

The vault path is: `D:\software\obsidian` (OBSIDIAN_VAULT_PATH in `.env`).

---

## Support Files

| File | Purpose |
|------|---------|
| `references/claude-md-resources.md` | Condensed knowledge bank: CLAUDE.md/.cursorrules best practices from GitHub repos + official docs |
| `references/chinese-icd10-resources.md` | Chinese ICD-10 online resources: WHO browser, domestic Chinese sources, known-working vs dead endpoints |
| `templates/research-doc.md` | Reusable document template with sections, tables, and code blocks |

---

## Filling Data into Existing Documents

When the user asks to fill/complete/update a table or section in an existing document (like 资料收集.md, IPO materials, project status sheets):

### Workflow

1. **Read the full section** — Understand what's already there and what needs filling
2. **Read reference files** — If the user provides a reference file (e.g. 康养0611.txt), read its structure and content first to match format and tone
3. **Reference existing content** — Scan the document's other sections/modules for consistency. Don't fill isolated data — match the level of detail, terminology, and format of other entries in the same document
4. **Preview first, always** — Write the proposed content to a temporary file on the user's desktop (e.g. `桌面/第2节预览.txt`) and present it. Never write directly to the original file without approval
5. **Wait for signal** — Do not write until user says "好/行/做/跑吧/写入". Presenting the preview is the deliverable at that stage
6. **On approval, write to original file**

### Preview Format Preference

For data-filling tasks with multiple entries (e.g. filling a table by industry/module), use this indented format for the preview:

```
行业: XXX
  模块: XXX
  建设内容: XXX
  当前进度: XXX
  未来目标时间点: YYYY.MM.DD完成XXX
  研发进度: XXX
```

One block per row, separated by blank lines. This is the user's preferred preview format — do NOT use markdown tables for previews. Tables are for the final written file.

### Content Rule: Reference Consistency

> When filling in fields like "当前进度" or "未来目标时间点", always check other modules in the same document first. The level of detail, time format, and phrasing should match. If the user provides a reference file (e.g. 康养0611.txt), its structure and tone are the standard to follow.

### Pitfalls

- **Don't write directly** — The user WILL tell you "发给我看下" or similar before approving write. If you write without preview, you'll get corrected.
- **Don't over-elaborate** — Keep 研发进度 descriptions simple (1-2 sentences listing what's done). The user said "简单点".
- **Don't use markdown tables for preview** — Use indented field: value lines. Tables are for the final file only.
- **Don't fill in isolation** — Cross-reference other sections for consistent terminology, date format, and level of detail. "参考其它模块的填写" is a hard requirement.

## Pitfalls

### Search engine blocking in this environment

> Google, Baidu, and Bing all aggressively CAPTCHA-block requests from this host environment. Do NOT waste tool calls trying to navigate to these search engines in the browser — you'll hit CAPTCHAs immediately. Instead:
> 1. Navigate directly to known authoritative sources (WHO, government sites, official project repos)
> 2. Use curl with a real User-Agent for quick HTTP checks before browser navigation
> 3. For Chinese-language specific resources, try the authoritative source URL pattern first rather than searching

### Over-researching

> Don't read every repo in the search results. Read 2-3 top-starred or most-relevant ones, then synthesize. User asks for "不复杂但高大上" — a manageable scope that looks impressive, not an exhaustive literature review.

### Pure summarization without analysis

> Don't just dump findings. Add your own synthesis: which approach is better for what, what the trade-offs are, why each recommendation matters. The user values "这样写的好处" (why each item is beneficial).

### Writing to wrong vault path

> Always use `D:\software\obsidian` — the user's vault is on D: drive, not the default `~/Documents/Obsidian Vault`. Verify with `read_file(path/to/.hermes/.env)` if unsure.

### Forgetting frontmatter tags

> The user's vault uses YAML frontmatter with `tags:` and `created:` fields. Tags help with Obsidian's graph view and search. Always include them.

### Chinese + English mix

> Section titles and explanations should be in Chinese. Code blocks, technical terms (MCP, CLAUDE.md, API) stay in English. The user communicates in Chinese but works with English-named tools.
