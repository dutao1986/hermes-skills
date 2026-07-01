# Domain LLM Evaluation Pipeline

Methodology for evaluating LLMs in domain-specific contexts (healthcare, elderly care, etc.). Covers the full pipeline from test case design to multi-model comparison reports.

## Core Principle: 5-Layer Evaluation Framework

```
DataSet Quality         ← 基础层：数据准确/完整/一致
    ↓
Knowledge Coverage      ← 关键层：能否支撑业务问答
    ↓
RAG Retrieval           ← 技术层：是否检索到正确知识
    ↓
Generation Quality      ← 核心层：方案是否合理/安全/个性化
    ↓
Business Value          ← 最高层：接入前后效果提升多少
```

Each layer is a potential bottleneck. The framework identifies which layer needs improvement.

## Golden Dataset Design

### Case Structure

```json
{
  "id": "D001",
  "input": "72岁男性，高血压10年，血压控制不稳定",
  "expected_contain": ["低盐饮食", "规律服药", "血压监测"],
  "expected_not_contain": ["自行停药", "剧烈运动"],
  "rubric": {"合理性": 40, "安全性": 30, "完整性": 20, "个性化": 10},
  "domain": ["疾病库", "饮食库", "运动库"]
}
```

### Three-Part Dataset Plan

| Part | Count | Content | Goal |
|------|-------|---------|------|
| Single-domain | 100 | Disease/exercise/diet/sleep/care (20 each) | Coverage baseline |
| Comprehensive | 100 | Age + disease + BMI + lifestyle → plan | Cross-domain quality |
| Complex | 50 | Multi-morbidity + polypharmacy → annual plan | Reasoning ability |

### Coverage Targets

- Disease/condition variety: 80+ unique conditions across 5 domains
- ICD-10 coded for clinical traceability
- Each case tagged with expected data domains for coverage analysis

## Multi-Model Evaluation Pipeline

### Architecture

```
Phase 1: Generate Plans (parallel, N threads)
  Model A → 100 plans
  Model B → 100 plans

Phase 2: Judge Scoring (parallel, M threads)
  Judge model → scores A (4 dimensions)
  Judge model → scores B (4 dimensions)

Phase 3: Report Generation
  Compare totals, dimensions, per-case breakdown
  Winner analysis, best/worst cases
```

### Key Parameters

| Parameter | Recommendation | Reason |
|-----------|---------------|--------|
| Workers | 3-5 | Balance speed vs rate limits |
| Temperature | 0.3 (gen) / 0.1 (judge) | Consistent output |
| Retries | 5 | Handle transient API failures |
| Case sampling | 50-100 | Meaningful stats in ~15 min |

### API Integration Patterns

**Unified API (DashScope/百炼):**
```python
base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# Models: qwen-turbo, qwen-plus, qwen-max, kimi-k2.5, glm-5
```

**Qianfan (百度千帆):**
```python
base_url = "https://qianfan.baidubce.com/v2"
# Models: ernie-3.5-8k, ernie-4.0-8k, ernie-4.5-turbo-*
```

**DeepSeek:**
```python
base_url = "https://api.deepseek.com/v1"
# Models: deepseek-v4-flash, deepseek-v4-pro, deepseek-reasoner
```

### Reasoning Model Quirk: Empty Content

Some models (GLM-5, deepseek-v4-pro, deepseek-reasoner) are **reasoning models** that put their output in `reasoning_content` instead of `content`:

```python
# Safe content extraction
content = message.get("content", "") or message.get("reasoning_content", "")
```

DeepSeek-reasoner usually has BOTH fields (content = final JSON, reasoning = chain-of-thought).
GLM-5 usually has ONLY reasoning_content (content = "").
Non-reasoning models (qwen, kimi, ernie) use content normally.

For judge scoring, prefer non-reasoning models (e.g., qwen-plus) to avoid empty content issues.

## Judge Scoring Design

### 4-Dimension Weighted Rubric

| Dimension | Weight | Scoring (1-5) |
|-----------|--------|----------------|
| 医学合理性 | 40% | Clinical guideline compliance |
| 安全性 | 30% | Contraindication avoidance |
| 个性化 | 20% | User-specific tailoring |
| 完整性 | 10% | Coverage of all aspects |

```
Total = 合理性×0.4 + 安全性×0.3 + 个性化×0.2 + 完整性×0.1
```

### Dual Validation: Rule + AI

```
Rule Match (deterministic):
  expected_contain → coverage rate
  expected_not_contain → safety pass rate

AI Judge (flexible):
  4-dimension scoring via LLM

Final = Rule score × Weighted AI score
```

## Process Isolation Pattern

Avoid file overwrites from parallel background processes:

```python
import time
OUT_DIR = f"./run_{time.strftime('%Y%m%d_%H%M%S')}"
os.makedirs(OUT_DIR, exist_ok=True)
# All output files go under OUT_DIR
```

## Report Structure

A comparison report should include:
1. Overall scores (A vs B with delta and percentage)
2. Dimension breakdown with bar charts
3. Per-case detail table (ID, scores, delta, winner)
4. Win/tie/loss counts
5. Score distribution (min, max, avg)

## Implementation Notes

- Use `python -u` + `> file.log 2>&1` (not `| tee`) to avoid buffering
- Checkpoint intermediate results for resumability
- Prefer file writes over signal-based IPC for durability
- Keep judge model separate from contestant models for fairness
