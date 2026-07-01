# Educational Series Topic Planning Template

When creating a multi-week educational series for certification exam preparation or skill building, use this structured approach to ensure comprehensive coverage and steady progression.

## Structure Principles

1. **8-Week Framework** - Standard for 2-month exam prep or skill building
2. **Topic Clustering** - Group related topics into 1-week blocks (5-7 days each)
3. **Progressive Difficulty** - Start with foundations, advance to complex scenarios
4. **Integrated Testing** - Weekly checkpoints (5 questions) + comprehensive final exam

## 8-Week Template

```
Week 1: Core Foundations (Day 1-7)
  Days 1-6: Individual topics (one concept per day)
  Day 7: Week 1 checkpoint (5 practice questions)

Week 2: Advanced Core (Day 8-14)
  Days 8-13: Advanced topics
  Day 14: Weeks 1-2 comprehensive test (5 questions)

Week 3: Major Component 1 (Day 15-21)
  Days 15-20: Component-specific topics
  Day 21: Component-specific skill

Week 4: Major Component 2 (Day 22-28)
  Days 22-27: Component-specific topics
  Day 28: Weeks 3-4 comprehensive test (5 questions)

Week 5: Major Component 3 (Day 29-35)
  Days 29-34: Component-specific topics
  Day 35: Week 5 checkpoint (5 questions)

Week 6: Practical/Toolchain (Day 36-42)
  Days 36-41: Tool/feature-specific topics
  Day 42: Week 6 checkpoint (5 questions)

Week 7: Cross-cutting Topics (Day 43-49)
  Days 43-48: Architecture, governance, best practices
  Day 49: Week 7 checkpoint (5 questions)

Week 8: Final Review + Exam Prep (Day 50-60)
  Days 50-56: Focused practice (10 questions/day by topic)
  Day 57: Error pattern analysis
  Day 58: High-frequency concept sprint
  Day 59: Full simulation exam (20 questions)
  Day 60: Exam readiness confirmation
```

## Daily Content Template

Each daily push must follow this structure for consistency:

```markdown
## 📮 [Series Name]·Day X [Topic]

⏱️ 预计阅读时间：15分钟 | 📝 自测时间：5分钟

---

▎核心概念

[Single concept explained in 5-8 lines, mobile-friendly]

---

▎🔥 高频考点 & 避坑指南

考点1：[Description]
  · Keywords to remember
  · Common pitfalls

考点2：[Description]
  · Keywords to remember
  · Common pitfalls

---

▎实战场景

[Specific business scenario + solution]

---

▎⚡️ 每日一练

题目：[Question content]
A. Option
B. Option
C. Option
D. Option

[Answer: X, Explanation: ...detailed reasoning...]

---

[Required Keyword]提醒：坚持学习，稳步备考 🎯
```

## Pitfalls to Avoid

1. **Skipping Day Numbers** - Always include "Day X" so users can track progress
2. **Answer Delay** - Publish answers in the NEXT day's push, not same-day
3. **Topic Overload** - One concept per day maximum. Quality > quantity.
4. **Missing Keyword** - Every message must contain the DingTalk security keyword
5. **Week Checkpoints** - Day 7, 14, 21, 28, 35, 42, 49 must be tests, not new content
6. **Final Week Focus** - Days 50-60 should be 100% practice tests, no new concepts

## Cron Job Prompt Requirements

When creating the educational series cron job, include in the prompt:

1. **Full topic list** - All 60 days enumerated in sequence
2. **Progression rule** - "Day 1 to Day 60依次推进，不要跳跃"
3. **Day tracking** - Agent must calculate current day from system date
4. **Answer publishing** - "模拟题答案在第二天推送开头公布"
5. **Format enforcement** - Reference the daily template explicitly
6. **Source material** - "使用 web_search 查找官方文档和最新资料"

## Example: ACP Big Data Engineer

See `references/aliyun-acp-study-plan.md` for a concrete 60-day example covering:
- MaxCompute (offline computing)
- Flink (stream computing)
- Hologres (real-time data warehouse)
- Elasticsearch (search and analytics)
- DataWorks (data development platform)
- Data governance and security
- Mock exams with 200+ practice questions

---

## Learning Series (Non-Certification)

For educational series where the goal is **knowledge building, not exam prep** — no daily quizzes, no weekly tests, no final exam. The reader learns one concept per day from a curated topic list.

### Structure Differences from Certification Prep

| Dimension | Certification prep | Learning series |
|-----------|-------------------|----------------|
| Goal | Pass exam | Build understanding |
| Scheduling | 8 weeks (60 days) | Flexible (e.g., 5 weeks × 5 days) |
| Daily test | ✅ Daily quiz | ❌ No quiz |
| Weekly test | ✅ Weekly checkpoint | ❌ No checkpoint |
| Answer format | Multiple choice | Open-ended explanation |
| Day numbering | Continuous Day 1-60 | Week-based or continuous |
| Keyword | Product/company name | Thematic (e.g., 钢铁侠 for fun) |

### 5-Week × 5-Day Pattern Template

Use this when you want to cover a topic in depth over 25 days with weekly themes:

```
Week 1 — Foundations (Days 1-5)
  Day 1: Overview — why this matters, what the dimensions are
  Day 2: Core concept A — deep dive
  Day 3: Core concept B — deep dive
  Day 4: Core concept C — deep dive
  Day 5: Core concept D — deep dive

Week 2 — Tooling & Practice (Days 6-10)
  Day 6: Tool/framework A — what, why, quick start
  Day 7: Tool/framework B — what, why, quick start
  Day 8: Tool/framework C — practical workflow
  Day 9: End-to-end walkthrough
  Day 10: Advanced tooling patterns

Week 3 — Application (Days 11-15)
  Days 11-15: Scenario-specific topics, deeper context

Week 4 — Advanced Topics (Days 16-20)
  Days 16-20: Pitfalls, edge cases, tradeoffs

Week 5 — Domain Specialization (Days 21-25)
  Days 21-25: Industry-specific applications, compliance, domain data
```

### Daily Article Structure (Learning Series)

Unlike certification prep, learning series articles use an **explanation-first** structure:

```markdown
## 📮 [Series Name] — Day X

> [Keyword]来送今天的小知识：[1-line hook or analogy]

---

▎今日主题：[Topic]

[Opening hook — relatable problem or misconception]

[Paragraph explaining the core concept]

▸ 要点1：[Name]
  · [Detail 1-2 lines]
  · [Detail 1-2 lines]

▸ 要点2：[Name]
  · [Detail 1-2 lines]
  · [Detail 1-2 lines]

---

▎为什么这个知识点很重要

[Why this matters in the reader's specific domain]

尤其在[读者领域]场景中：
  · [Domain-specific application 1]
  · [Domain-specific application 2]

---

▎一句话总结

**Key takeaway in bold**

[Bridge to next day]

---

▎明日预告

[Next day's topic — intriguing teaser]

[Keyword]提醒：[Tagline] 🦾
```

### Content Placement within the Article

Per the conversation history pattern, the DingTalk mobile-optimized educational article follows this mental flow:

1. **Hook** — Relatable opening that frames a problem the reader has felt (e.g., "跑分和实际体验对不上")
2. **Body** — Two-part explanation: (a) What the concept IS, (b) Why simple scores miss the point
3. **Domain relevance** — Why this matters specifically to the reader's industry/situation
4. **Application** — How to apply the insight (concrete, actionable)
5. **Closure** — One-sentence summary + teaser for tomorrow

### Example: LLM Evaluation 25-Day Plan

See `references/topic-plan-sequences.md` for the full 25-day topic list under the "LLM Evaluation Plan" section.

### Template File

A reusable daily-article template specifically for educational/learning series content is available at `templates/educational-evaluation-template.md` in this skill directory.

This template is directly reusable for any certification exam prep or skill-building series.