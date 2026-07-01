# Sequential Topic Plan — Multi-Week Learning/Content Series

For recurring DingTalk pushes that teach a subject over days or weeks. Use this when you need 20+ consecutive unique daily topics organized into thematic weeks.

## Structure

Each week has a theme. Each day within the week covers one specific sub-topic. Topics rotate sequentially without repetition.

```
Week 1 — Foundation (Days  1-5)
Week 2 — Tooling     (Days  6-10)
Week 3 — Advanced    (Days 11-15)
Week 4 — Specialization (Days 16-20)
Week 5 — Domain Application (Days 21-25)
```

## Pattern Template

```markdown
### Rotation plan (update `current_day` each run)

current_day = XX  (increment after each successful push)

Weeks:
1: [Theme A — Days 1-5]
2: [Theme B — Days 6-10]
3: [Theme C — Days 11-15]
4: [Theme D — Days 16-20]
5: [Theme E — Days 21-25]

Day {current_day} topic:
[Single specific sub-topic for this day]
```

## Embedding in a Cron Prompt

Place the plan in the cron prompt with explicit instructions:

- "每天从以下方向选1-2个深入讲，每天内容不重复"
- List each week's day-by-day topics
- Tell the agent to pick based on the day number (agent can't persist state, so include the full list every time)
- Optionally, append a **domain annotation** to each day's topic for reader-specific context

### Domain Customization

For a generic topic like "评测集建设和维护", add the reader's domain to make it relevant:

```
Without domain: "评测集建设和维护——怎么做版本管理"
With domain (e.g. 康养): "康养领域评测集建设——怎么做版本管理"
```

This works for any industry: append `[行业]` before or after the generic topic title, or add a separate "在[行业]场景中的特殊考虑" subsection in the article body.

## Example: LLM Evaluation Plan

```
第一周：基础入门
1. 大模型评测有哪些维度？为什么不能只看跑分
2. 主流公开基准详解：MMLU 到底在测什么
3. 中文模型评测：C-Eval / CMMLU / CBLUE 有什么区别
4. 代码能力评测：HumanEval / MBPP / SWE-bench
5. 推理能力评测：GSM8K / MATH / BBH

第二周：工具与实操
6. OpenCompass 框架入门
7. lm-evaluation-harness 是什么、怎么用
8. HuggingFace + evaluate 库直接跑评测
9. 从下载模型到出报告：完整流程
10. 如何用 vLLM + OpenCompass 批量测模型

第三周：场景化评测
11. 什么是场景化评测
12. 如何建评测集——实战思路
13. 如何设计 Prompt 模板让评测更稳定
14. LLM-as-Judge 打分机制
15. 人工评测 vs 自动评测

第四周：进阶与避坑
16. 数据污染问题
17. 评测集建设和版本管理
18. 多模型同场对比——控制变量
19. 从评测结果到改进方案
20. 大模型选型实战

第五周：行业专题
21. 行业数据特点
22. 领域标准评测集
23. 场景化问答准确性
24. 隐私合规与脱敏
25. 场景 RAG 评测
```

## When to Use This vs AI Digest

| Pattern | Topic plan sequence | AI daily digest |
|---------|-------------------|-----------------|
| Content scope | Single subject, deep dive | General news & tips |
| Duration | 3-5 weeks, then restart | Ongoing, continuous |
| Agent needs | web_search for fact-checking, topic fixed | web_search for fresh news daily |
| Reader expectation | Learning path, progressive | Fresh reading, varied |
