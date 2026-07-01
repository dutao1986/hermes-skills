# Disease → Risk Auto-Mapping Pattern

## Problem

A user selects a disease (e.g., 原发性高血压). The system should **automatically** determine which risks are relevant, without requiring the user to also manually pick sleep types or risk categories.

## Data Model Reality

The granularity mismatch is the core challenge:

| Table | Field | Granularity | Sample Values |
|-------|-------|:-----------:|---------------|
| `disease` | `sleep_issues` | **105+ granular terms** | 夜间多尿, 心悸致入睡困难, 晨僵疼痛致早醒, 夜间阵发性呼吸困难, 昼夜节律紊乱 |
| `risk` | `sleep_issue_name` | **6 coarse categories** | 入睡困难, 夜醒, 早醒, 呼吸障碍, REM异常, 节律紊乱 |

Direct text matching (e.g., `LIKE '%夜间多尿%'`) fails because the granularity mismatch means only 3 terms overlap (入睡困难, 夜醒, 早醒).

## Solution: Explicit Mapping Table

Build a flat lookup dict mapping every granular `sleep_issues` term to its parent `sleep_issue_name` category:

```python
SLEEP_ISSUE_TO_RISK_CATEGORY = {
    # 入睡困难 (sleepIssueCode 1)
    "入睡困难": "入睡困难",
    "焦虑失眠": "入睡困难",
    "焦虑相关入睡困难": "入睡困难",
    "条件性觉醒": "入睡困难",
    "睡眠努力悖论": "入睡困难",
    "肌肉紧张致浅睡": "入睡困难",
    "心悸致入睡困难": "入睡困难",
    "瘙痒致入睡困难": "入睡困难",
    "鼻塞咳嗽致入睡困难": "入睡困难",
    "不宁腿": "入睡困难",
    "不宁腿综合征": "入睡困难",

    # 夜醒 (sleepIssueCode 2)
    "夜醒": "夜醒",
    "夜间多尿": "夜醒",
    "夜尿": "夜尿",  # direct risk match
    "夜尿增多": "夜尿",
    "尿频": "夜醒",
    "起夜频繁": "夜醒",
    "频繁觉醒": "夜醒",
    "夜间觉醒": "夜醒",
    "易醒": "夜醒",
    "夜间睡眠破碎": "夜醒",
    "片段化睡眠": "夜醒",
    "睡眠片段化": "夜醒",
    "浅睡": "夜醒",
    "睡眠效率下降": "夜醒",
    "维持睡眠困难": "夜醒",
    "觉醒": "夜醒",
    "夜间憋醒": "夜醒",
    "憋醒": "夜醒",
    "呼吸困难致不能平卧": "夜醒",
    "端坐呼吸": "夜醒",
    "平卧呼吸困难": "夜醒",
    "夜间阵发性呼吸困难": "夜醒",
    "阵发性夜间呼吸困难": "夜醒",
    "咳嗽致觉醒": "夜醒",
    "咳嗽呼吸困难": "夜醒",
    "咳嗽咳痰致觉醒": "夜醒",
    "反流相关咳嗽": "夜醒",
    "烧心致夜间觉醒": "夜醒",
    "腹痛夜间加重致觉醒": "夜醒",
    "腹痛腹泻致夜醒": "夜醒",
    "腹胀不适致辗转": "夜醒",
    "体位性疼痛致夜醒": "夜醒",
    "体位改变眩晕致觉醒": "夜醒",
    "翻身痛觉醒": "夜醒",
    "痉挛痛致觉醒": "夜醒",
    "静息痛致夜醒": "夜醒",
    "疼痛觉醒": "夜醒",
    "疼痛瘙痒": "夜醒",
    "瘙痒": "夜醒",
    "瘙痒觉醒": "夜醒",
    "盗汗致觉醒": "夜醒",
    "夜间低血糖": "夜醒",
    "夜间低血糖觉醒": "夜醒",
    "夜间头痛觉醒": "夜醒",
    "头痛夜间发作致觉醒": "夜醒",
    "夜间发作致觉醒": "夜醒",
    "夜间胸痛致觉醒": "夜醒",
    "胸痛失眠": "夜醒",
    "心悸": "夜醒",
    "心动过速": "夜醒",
    "夜间起立头晕": "夜醒",
    "夜间骨痛": "夜醒",
    "触觉过敏致夜醒": "夜醒",
    "胃食管反流": "夜醒",
    "胎儿活动致觉醒": "夜醒",
    "夜尿": "夜醒",

    # 早醒 (sleepIssueCode 3)
    "早醒": "早醒",
    "晨僵疼痛致早醒": "早醒",

    # 呼吸障碍 (sleepIssueCode 4 — mixed with REM)
    "打鼾": "呼吸障碍",
    "打鼾加重": "呼吸障碍",
    "OSA": "呼吸障碍",
    "OSA合并": "呼吸障碍",
    "OSA风险增高相关打鼾": "呼吸障碍",
    "呼吸暂停样周期性波动致微觉醒": "呼吸障碍",
    "睡眠呼吸紊乱": "呼吸障碍",

    # REM异常 (sleepIssueCode 4 — mixed with Respiration)
    "RBD": "REM异常",
    "REM反跳": "REM异常",
    "REM睡眠行为紊乱风险": "REM异常",
    "噩梦": "REM异常",
    "夜间意识波动": "REM异常",
    "运动症状翻身困难": "REM异常",

    # 节律紊乱 (sleepIssueCode 5)
    "昼夜节律紊乱": "节律紊乱",
    "节律紊乱": "节律紊乱",
    "日间嗜睡": "节律紊乱",
    "日间嗜睡波动": "节律紊乱",
    "日间不可抗拒睡眠": "节律紊乱",
    "嗜睡但睡眠质量差": "节律紊乱",
    "发作后嗜睡节律紊乱": "节律紊乱",
    "复发打鼾与日间嗜睡风险": "节律紊乱",
    "日落综合征": "节律紊乱",
    "夜间游走": "节律紊乱",
    "游走": "节律紊乱",
    "血管性认知下降相关夜间行为": "节律紊乱",
    "跌倒恐惧致浅睡": "节律紊乱",
    "失眠": "节律紊乱",
    "疲劳": "节律紊乱",

    # 其他 — 一般归类到夜醒或入睡困难
    "药物相互作用": "夜醒",
    "药物相关失眠": "入睡困难",
    "镇静类药物嗜睡": "节律紊乱",
    "潮热失眠": "入睡困难",
    "疼痛相关失眠": "入睡困难",
    "夜间喘息": "呼吸障碍",
    "咳嗽": "呼吸障碍",
    "皮肤瘙痒": "夜醒",
    "肢体灼痛": "夜醒",
}
```

## Pipeline

```
User selects disease (e.g., 原发性高血压 I10)
    │
    ▼
Query disease.sleep_issues → "夜间多尿,入睡困难,片段化睡眠"
    │
    ▼
Split by comma, strip each term
    │
    ▼
Map each term via SLEEP_ISSUE_TO_RISK_CATEGORY
  → ["夜醒", "入睡困难", "夜醒"]
  → Deduplicated: ["夜醒", "入睡困难"]
    │
    ▼
Query risk table WHERE sleep_issue_name IN ("夜醒", "入睡困难")
  → Returns risks R001, R002, R003, R004, R005, R008, R009, R010, R011, R016...
    │
    ▼
Further filter by disease relevance (e.g., 高血压+利尿剂→R011夜尿风险 is relevant)
    │
    ▼
Query plan table WHERE risk_id IN (...)
  → Returns matched intervention plans
```

## Deduplication + Scoring

When multiple diseases contribute overlapping risk categories:

```python
from collections import Counter

risk_hits = Counter()  # sleep_issue_name → hit count
risk_sources = {}      # sleep_issue_name → [disease_names...]

for disease in selected_diseases:
    for term in disease["sleep_issues"].split(","):
        term = term.strip()
        category = SLEEP_ISSUE_TO_RISK_CATEGORY.get(term)
        if category:
            risk_hits[category] += 1
            risk_sources.setdefault(category, set()).add(disease["disease_name"])

# Then query risks matching those categories
# Sort: categories with most disease hits first
prioritized = sorted(risk_hits.items(), key=lambda x: -x[1])
```

## When to Use

This replaces the "user manually picks sleep types" approach when:
- The user has already selected diseases
- The disease table has granular `sleep_issues` data
- The risk table is organized by coarse `sleep_issue_name` categories
- You want the system to be smarter, not more cluttered with checkboxes

## When NOT to Use

- The disease table lacks granular `sleep_issues` (keyword-only)
- Users explicitly want to override the auto-mapping (add manual override UI)
- Risk table has direct disease_id foreign key (then use that instead)

## Verification

Before shipping, verify at least these edge cases:

| Disease | sleep_issues | Expected risk categories | Verdict |
|---------|-------------|-------------------------|---------|
| 原发性高血压 (I10) | 夜间多尿,入睡困难,片段化睡眠 | 夜醒 + 入睡困难 | ✅ |
| 帕金森病 | 夜间运动症状,REM异常 | REM异常 | ✅ |
| 慢阻肺 | 夜间喘息,咳嗽致觉醒 | 呼吸障碍 + 夜醒 | ✅ |
| 2型糖尿病 | 夜间低血糖觉醒,多尿 | 夜醒 | ✅ |
