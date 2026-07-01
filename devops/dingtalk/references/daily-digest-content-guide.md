# AI Daily Digest — Content Structure Guide

This reference defines the content format and topic selection for a high-quality daily AI digest (~1500-2500 words, ~5 min reading). Based on proven patterns.

## Recommended Section Mix

Pick **2-3 sections** per day from the list below. Do not cram all of them — depth > breadth.

▸ 1 — Claude Code / AI coding tool deep-dive
  · Practical, command examples
▸ 2 — AI Agent principle explanation
  · Conceptual, accessible analogy
▸ 3 — Open-source project recommendation
  · Evaluative, quick-start included
▸ 4 — Industry news / framework updates
  · Brief, high-signal
▸ 5 — Prompt engineering / RAG / LLM internals
  · Educational, mechanism-focused

## Article Structure Template

```
📮 AI 每日深度阅读 — YYYY/MM/DD

> Lead sentence teasing the 2-3 topics below.

---

▎Claude Code 实战：具体技巧标题

(Explain one specific technique. Include A and B and a concrete example or command.)

▸ 关键命令 / 配置片段：
  · 命令 1
  · 命令 2
  · 命令 3

▸ 参数对比：
  · 参数A — 作用：xxx，适用场景：yyy
  · 参数B — 作用：xxx，适用场景：yyy

---

▎Agent 原理：概念标题

(Explain an AI concept in plain terms with analogies.)
- The "why" first, then the "how"
- Minimal diagram in text where helpful
- Connect back to something the reader can try today

---

▎开源推荐：项目名

(Project URL and one-liner value prop.)

**核心特性：**
  · Feature 1
  · Feature 2
  · Feature 3

**快速上手：**
  命令 1
  命令 2
  命令 3

**为什么推荐：** 1-2 sentences on real-world use case.

---

▎今日快讯

  · Notable news item 1
  · Notable news item 2
  · Notable news item 3

---

[Sign-off with required keyword/persona]
```

## Content Research (No web_search tool)

There is no `web_search` tool in Hermes. Use these alternatives:

- **Hacker News Firebase API** — fastest: `curl -s "https://hacker-news.firebaseio.com/v0/topstories.json"` then fetch individual items
- **browser_navigate** to HN, Anthropic blog, Mistral blog, DeepMind blog
- **HN Algolia search** — `https://hn.algolia.com/` for topic-specific queries

See the main SKILL.md for full details on the content research workflow.

1. **No filler** — Every paragraph should teach something actionable or explain something non-obvious.
2. **Commands must be runnable** — If you show a command, it should be copy-paste valid (unless redacted).
3. **One deep topic > three shallow ones** — Better to fully explain one concept than skim three.
4. **Include the "why"** — Don't just say "use --max-turns", explain what problem it solves and how the mechanism works.
5. **Cite sources** — For news items, mention the source when relevant.

## Keyword Compliance

If the DingTalk robot enforces a custom keyword, the keyword MUST appear in the `text` field of the JSON payload. Natural placement:

  · In the lead sentence: "Keyword today covers three topics..."
  · As a sign-off: "Keyword reminds you: keep learning every day 🦾"

Do NOT just append it as invisible text — integrate it naturally into readable content.
