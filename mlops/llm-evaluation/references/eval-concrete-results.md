# Evaluation Results: qwen-turbo vs qwen-plus

实际评测结果存档。基于 50 条 Golden Dataset Case，选手为千问系模型，裁判为 deepseek-reasoner。

## Overall Results

| Metric | qwen-turbo | qwen-plus | Gap |
|--------|:----------:|:---------:|:---:|
| **Composite Score** | **4.21** | **4.60** | **+0.40 (9.5%)** |
| 医学合理性 (40%) | 4.29 | 4.64 | +0.35 |
| 安全性 (30%) | 4.57 | 4.86 | +0.29 |
| 个性化 (20%) | 3.11 | 4.00 | **+0.89** ← 最大差距 |
| 完整性 (10%) | 4.57 | 4.96 | +0.39 |

## Win/Loss Statistics

| Outcome | Count |
|---------|:-----:|
| Plus wins (差距 > 0.3) | 7 |
| Ties | 7 |
| Turbo wins | 0 |
| Effective cases (both scored) | 14/50 |

## Key Findings

1. **个性化是最大差距** — Turbo 方案偏模板化，Plus 能针对具体病情给出个性化建议
2. **安全性和完整性差距小** — 基础医学知识两家模型都掌握得不错
3. **Plus 最大胜出 Case** — C16(听力障碍 +1.3)、D05(COPD +1.25)、C03(阿尔茨海默 +1.15) — 越复杂越显优势
4. **Turbo 唯一亮眼 Case** — E06(肥胖减重)简单场景下 Turbo 更简洁实用

## Judge Reliability Issue

Judge (deepseek-reasoner) 的可靠性是最大瓶颈：
- 有效双评分仅 14/50 = 28%
- 仅 Turbo 评分: 15/50
- 仅 Plus 评分: 9/50
- 双零: 12/50 (两轮评分都失败)

原因：deepseek-reasoner 在并发压力下约 30% 调用返回空 content（只在 reasoning_content 里有内容，没产出最终 JSON 输出）。
