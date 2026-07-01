# Daily Article Template — Educational / Learning Series (LLM Evaluation Style)

Use this template when pushing educational content to DingTalk as part of a
multi-day learning series (non-certification). Replace all {PLACEHOLDER}s.

## Template

```
## 📮 {SERIES_NAME} — Day {N}

> {KEYWORD}来送今天的小知识：{1-LINE_HOOK_OR_ANALOGY}

---

▎今日主题：{TOPIC_TITLE}

{OPENING_HOOK — Relatable problem statement. 2-4 lines.}

{CORE_CONCEPT_EXPLANATION — What this is, at a high level.
Keep this to 3-4 short paragraphs, each 3-4 lines max on mobile.}

▸ {POINT_1_NAME}：
  · {KEY_DETAIL_1}
  · {KEY_DETAIL_2}

▸ {POINT_2_NAME}：
  · {KEY_DETAIL_3}
  · {KEY_DETAIL_4}

---

▎为什么这个知识点很重要

{RELEVANCE_TO_READER — Why this matters in their domain/situation.}

尤其在{READER_DOMAIN}场景中：
  · {DOMAIN_APPLICATION_1}
  · {DOMAIN_APPLICATION_2}

---

▎一句话总结

**{KEY_TAKEAWAY_IN_BOLD}**

{BRIDGE_TO_NEXT_DAY}

---

▎明日预告

{NEXT_DAY_TOPIC_TEASER}

{KEYWORD}提醒：每天学一点，{THEME}不迷路 🦾
```

## Template Usage Notes

### When to use this template
- Multi-day educational series about **concepts** (not exam prep)
- Each day covers one concept in depth
- Goal is understanding, not test scores
- Reader has domain context (e.g., "doing LLM evaluation for elderly care")
- No daily quiz, no weekly test

### When to use the exam-prep template instead
- Certification exam preparation
- Daily quizzes with multiple-choice questions
- Weekly checkpoints
- The goal is passing an exam

### Day numbering
If this is the first push of the series, Day = 1.
If continuing from a previous push, use the next number in sequence.
Use session_search to find the last push's day number.

### Keyword placement
- Place the required DingTalk keyword in the opening quote ("{KEYWORD}来送今天...")
- Or in the closing line ("{KEYWORD}提醒：...")
- The keyword MUST appear in the `text` field of the DingTalk payload (title field is NOT checked)
- If multiple keywords are configured, at least one must appear

### Mobile formatting rules (DingTalk-specific)
- No tables — use ▸ / · indented lists instead
- No fenced code blocks with language specifiers — use indented 2-space blocks
- Each paragraph: max 3-4 lines, then a blank line
- Every line under ~40 Chinese characters
- Key conclusion first in each section (inverted pyramid)
- Emoji on section headers for visual scanning
- `---` separators between major sections
- ▎ for sub-headings (replaces ### which is too heavy on mobile)

### Content structure rules
- Hook: relatable problem → reader thinks "I've felt this"
- Body: two-part explanation (what it IS + why simple answers fail)
- Domain relevance: tie to reader's specific industry/role
- Application: concrete, actionable takeaway
- Closure: one-sentence summary + tomorrow's teaser

### Example article structure
For an LLM evaluation article:
```
Hook: "跑分和实际体验对不上" (relatable pain point)
Point 1: What the evaluation dimension measures
Point 2: Why scores alone are misleading
Relevance: How this applies to the reader's domain
Takeaway: Actionable one-liner
```
