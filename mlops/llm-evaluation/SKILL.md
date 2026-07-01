---
name: llm-evaluation
category: mlops
description: >-
  Structured LLM evaluation framework: Golden Dataset construction,
  multi-model inference, LLM-as-a-Judge scoring, and visual comparison reports.
  Includes healthcare/elderly-care specific evaluation criteria (5-layer framework).
triggers:
  - "evaluate model"
  - "compare models"
  - "benchmark"
  - "golden dataset"
  - "llm as judge"
  - "盲评"
  - "模型评测"
  - "model scoring"
  - "评测打分"
  - "reasoning model"
  - "reasoning_content"
  - "glm-5"
---

# LLM Evaluation: Golden Dataset + LLM-as-a-Judge

## Overview

A proven pipeline for evaluating and comparing LLMs on domain-specific tasks:

1. **Build a Golden Dataset** — structured test cases with expected outputs
2. **Run model inference** — let each candidate model generate answers
3. **LLM-as-a-Judge** — use a stronger model to score outputs across defined dimensions
4. **Comparison report** — visualize differences, find weak spots

## Golden Dataset Structure

Each test case MUST include these fields:

```json
{
  "id": "D01",
  "input": "病例/问题描述（给模型的输入）",
  "expected_contain": ["要点1", "要点2", "要点3"],
  "disease": "关联疾病名称",
  "domain": ["依赖数据域1", "依赖数据域2"]
}
```

- `expected_contain`: the key points the ideal answer MUST include. Used by the judge as a reference (not a rigid checklist — judge evaluates holistically).
- `domain`: tracks which knowledge bases are needed. Enables coverage analysis.

### Suggested distribution

| Type | Count | Coverage |
|------|-------|----------|
| Single-domain questions | 20 per domain | Knowledge coverage |
| Comprehensive cases | 100 total | Cross-domain generation |
| Complex multi-condition cases | 50 total | Expert composite score |

## 5-Layer Evaluation Framework (Healthcare-specific)

Two complementary frameworks exist:

1. **Data-centric framework** (`references/healthcare-5-layer-framework.md`) — evaluates data quality, knowledge coverage, RAG retrieval, generation quality, and business value.

2. **Agent-centric framework** (`references/agent-5-layer-evaluation-framework.md`) — evaluates end-to-end agent output: knowledge base quality (30%), retrieval quality (20%), reasoning quality (25%), safety (15%), and user value (10%). Includes concrete scoring templates and a dataset value chain. Use for elderly-care AI agents that combine structured datasets with LLM reasoning.

```
Layer 1: Data Quality        → 完整性/准确性/一致性/唯一性
Layer 2: Knowledge Coverage  → 测试问题集覆盖率 ≥ 90%
Layer 3: RAG Retrieval       → Top1 ≥ 80%, Top3 ≥ 90%
Layer 4: Generation Quality  → 专家4维度评分 (核心)
Layer 5: Business Value      → 接入前后效果对比
```

## LLM-as-a-Judge Protocol

### Model selection strategy

| Role | Choice | Rationale |
|------|--------|-----------|
| Contestant A | Fast/light model | Lower cost, faster |
| Contestant B | Full-capability model | Should produce measurably better output |
| Judge | Best available model | Needs reasoning chain capability |

Expected score gap: 0.5–1.5 points between contestants when using appropriately different models (lightweight vs flagship).

### Contestant pair recommendations (Chinese providers)

For evaluations on Chinese LLM providers, these contestant pairs provide a meaningful spread:

| Weak contestant | Strong contestant | Why the spread works |
|-----------------|-------------------|---------------------|
| `qwen-turbo` | `qwen-plus` / `qwen-max` | Same provider, clear capability tier |
| `ernie-3.5-8k` | `ernie-4.0-8k` / `ernie-5.0` | Baidu Qianfan, similar price tiering |
| `kimi-k2.5` | `kimi-k2-thinking` | Moonshot Kimi, reasoning vs non-reasoning |
| `deepseek-v4-flash` | `deepseek-v4-pro` | DeepSeek, fast vs reasoning |

**Pick one pair** per evaluation run — cross-provider comparison is valid but introduces confounding variables (latency, API behavior, instruction-following differences).

### Judge model selection: prefer non-reasoning models

While the table above suggests "Best available model," **non-reasoning models produce more reliable judge JSON output**:

| Judge Model | Reliability | Notes |
|-------------|-------------|-------|
| `qwen-plus` | ⭐⭐⭐⭐⭐ | Non-reasoning, always outputs `content`, fast, no rate limiting |
| `deepseek-reasoner` | ⭐⭐⭐⭐ | ~85% success under load; has BOTH `content` (JSON) + `reasoning_content` (chain-of-thought) |
| `kimi-k2.5` | ⭐⭐⭐⭐ | Non-reasoning, stable, less specialized for medical domains |
| `deepseek-v4-pro` | ⭐⭐ | Reasoning model — `content` is ALWAYS empty, unusable as judge |
| `glm-5` | ⭐⭐ | Reasoning model — `content` is ALWAYS empty, unusable as judge |

**Recommendation**: Use `qwen-plus` as the primary judge for reliable JSON scoring. Use `deepseek-reasoner` as a fallback when you need reasoning traceability.

### Baidu 千帆 (ERNIE) access

Baidu Qianfan accepts BCE IAM keys directly as Bearer tokens — no OAuth token exchange needed:

```bash
# Key format: bce-v3/ALTAK-{access_key}/{secret_key}
# Used directly at:
curl https://qianfan.baidubce.com/v2/chat/completions \
  -H "Authorization: Bearer bce-v3/ALTAK-xxx/xxx" \
  -d '{"model":"ernie-3.5-8k","messages":[{"role":"user","content":"hi"}]}'
```

**Model name pitfalls**: `ernie-speed-8k` and `ernie-lite-8k` return 401 with BCE keys. Always start with `ernie-3.5-8k` which has widest availability.

### Multi-provider Hermes configuration

To add Chinese providers to Hermes for evaluation scripts:

```yaml
# ~/.hermes/config.yaml
providers:
  dashscope:
    base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
    api_key_env: DASHSCOPE_API_KEY
  qianfan:
    base_url: "https://qianfan.baidubce.com/v2"
    api_key_env: QIANFAN_API_KEY
```

And add the env vars to `.env`. Note: Hermes' built-in DashScope provider reads `DASHSCOPE_API_KEY`, NOT `QWEN_API_KEY` — set both.

### Provider discovery flow

Before writing the evaluation script, always verify provider availability:

1. **Check configured providers** — inspect `hermes config show` or `.env` for API keys
2. **Test each API key** — curl a chat completion with a trivial prompt
3. **List available models** — call `GET /v1/models` on each provider endpoint
4. **Select models by tier** — pick one light + one heavy from the same or different providers
5. **Verify judge model** — confirm it returns reasoning content if possible

See `references/provider-setup.md` for concrete provider endpoints, model names, and selection tables.

### Judge Prompt Template

```
你是[领域]专家评审员。请根据以下维度对AI生成的方案评分（1-5分）：

Case信息：
{input}

AI生成的方案：
{model_output}

参考标准（需包含但不限于）：
{expected_contain}

评分维度：
1. {dim1_name}（权重{dim1_weight}%）：{dim1_description}
2. {dim2_name}（权重{dim2_weight}%）：{dim2_description}
3. {dim3_name}（权重{dim3_weight}%）：{dim3_description}
4. {dim4_name}（权重{dim4_weight}%）：{dim4_description}

请输出JSON格式：
{{评分结果JSON结构}}
```

### Blind evaluation

The judge MUST NOT know which model produced which answer. Shuffle the order when presenting A vs B outputs.

### Concrete script structure (Python)

The evaluation script should have 4 clear modules:

```python
# 1. Config — provider endpoints, model names, API keys
CONFIG = {
    "contestant_a": {"provider": "qwen", "model": "qwen-turbo", "base_url": "...", "api_key": "..."},
    "contestant_b": {"provider": "qwen", "model": "qwen-plus", ...},
    "judge": {"provider": "deepseek", "model": "deepseek-reasoner", ...},
    "judge_prompt_template": "...",  # From LLM-as-a-Judge section above
}

# 2. API caller — reusable function with error handling, retry, timeout
def call_model(provider, model, messages, max_tokens=1024): ...

# 3. Scoring — send model output + expected_contain to judge
def score_case(case, model_output): ...
# Returns {"合理性": X, "安全性": X, "个性化": X, "完整性": X}

# 4. Report — generate HTML with radar charts, tables, score distributions
def generate_report(results_a, results_b, cases): ...
```

### Parallelization pattern

```python
import concurrent.futures

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
    futures = [ex.submit(call_model, config, case) for case in cases]
    for f in concurrent.futures.as_completed(futures):
        results.append(f.result())
```

### Automated Pipeline Steps

1. **Load** Golden Dataset from JSON
2. **Infer** — call each contestant model on every case (parallelize 3–5 at a time)
3. **Score** — call judge model on each output per case
4. **Aggregate** — compute per-dimension averages, weighted composite score
5. **Report** — output comparison HTML with:
   - Radar chart (4 dimensions, both models)
   - Score distribution histogram
   - Best/worst cases per model
   - Per-case detail table
   - Judge's reasoning for borderline cases
## Pitfalls

- **Self-bias**: the judge model tends to prefer its own model family. Mitigate by using a different (stronger) model family as judge.
- **Position bias**: if presenting A and B side-by-side, the judge may favor the first. Always shuffle order per case.
- **Reference rigidity**: `expected_contain` is a reference, not a checklist. A valid answer may use different wording. Set the judge prompt to evaluate holistically.
- **API cost**: 100 cases × 2 models + 100 cases × 2 scoring calls = 400 API calls. Batch or parallelize to reduce wall time.
- **Expert calibration**: AI-only scoring hits ~70–80% accuracy vs experts. Always do expert spot-checks (20% sample) and apply a calibration coefficient.

### 🚨 Reasoning model `content` vs `reasoning_content` trap

Some models (GLM-5, DeepSeek Reasoner) return output in the `reasoning_content` field
rather than `content`, or in both. This causes silent failures if your script only reads `content`.

**Pattern across providers:**

| Model | `content` field | `reasoning_content` field | Script handling |
|-------|:-:|:-:|-----------------|
| Qwen (all) | ✅ Final output | ❌ Not present | Read `content` |
| DeepSeek Reasoner | ✅ Final output (JSON) | ✅ Thinking chain | Read `content` (ignore reasoning) |
| GLM-5 / GLM-5.1 | ❌ Empty | ✅ Full output | Read `reasoning_content` |
| GLM-4.x | ✅ Full output | ❌ Not present | Read `content` |

**Fix**: always use a fallback: `content = message.get("content", "") or message.get("reasoning_content", "")`

This correctly handles all three patterns:
- Qwen: `content` is truthy → uses content ✅
- GLM-5: `content` is empty falsy → falls to `reasoning_content` ✅
- DeepSeek Reasoner: `content` is truthy → uses content (not reasoning chain) ✅

### 📝 Judge JSON parsing strategy

The judge's response is supposed to be strict JSON, but in practice it may contain
extra text before/after or nested braces. A simple regex can fail.

**Robust parsing approach (three fallbacks):**

```python
def parse_scores(text):
    # Strategy 1: Match outermost JSON object
    m = re.search(r'\{[^{}]*\}', text, re.DOTALL)
    if m:
        try: return json.loads(m.group())
        except: pass
    # Strategy 2: Find {...} with depth handling for nested objects
    depth = 0; start = -1
    for i, c in enumerate(text):
        if c == '{': 
            if depth == 0: start = i
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0 and start >= 0:
                try: return json.loads(text[start:i+1])
                except: pass
    # Strategy 3: Match any key:value patterns
    scores = {}
    for dim in ["合理性","安全性","个性化","完整性"]:
        m = re.search(rf'["\']{dim}["\']\s*:\s*([\d.]+)', text)
        if m: scores[dim] = float(m.group(1))
    if len(scores) >= 3:
        return scores
    return None  # caller handles None with retry or default
```

### 🚦 Rate limiting behavior by provider

| Provider | Endpoint | Safe parallelism | Notes |
|----------|----------|:-:|-------|
| Qwen (DashScope) | `dashscope.aliyuncs.com` | 10+ threads | Very stable, no rate limiting observed |
| DeepSeek | `api.deepseek.com` | **3-5 threads** | **CRITICAL: at 10 threads, ~72% of judge calls fail** (return empty content or non-parseable JSON). At 3 threads with retries, success rate improves to ~28-50%. |
| GLM (z.ai) | `api.z.ai` | **1-2 threads** | Extremely aggressive rate limiting — even single calls get 429 when loaded. Always start with 1-2 workers and add `time.sleep(0.5)` between calls via a threading lock. |

**z.ai GLM strategy**:
```python
_glm_lock = threading.Lock()
_glm_last_call = 0

def call_glm(messages, **kwargs):
    global _glm_last_call
    with _glm_lock:
        now = time.time()
        if now - _glm_last_call < 1.0:
            time.sleep(1.0 - (now - _glm_last_call))
        _glm_last_call = time.time()
    return call_api(GLM_URL, GLM_API_KEY, model, messages, retries=5, **kwargs)
```

### ⚖️ Judge JSON reliability

**The judge model is the bottleneck.** In real runs with deepseek-reasoner, only ~28% of scoring calls returned valid, parseable JSON. This is NOT a prompt issue — it's model behavior.

**Mitigations (in order of effectiveness):**

1. **Reduce parallelism** — 3 threads for judge scoring, not 5-10. Higher concurrency increases failure rate.
2. **Multiple retries** — 5 retries with exponential backoff (3, 6, 12, 24, 48s).
3. **Three-level JSON parser** (see "Judge JSON parsing strategy" above) — regex → depth parser → key:value fallback.
4. **Run a re-scoring pass** — after initial scoring, re-run all failed cases with 3 workers and 5+ retries.
5. **Alternative judge model** — consider qwq-plus or qwen-max if deepseek-reasoner's reliability doesn't improve.

Even with all mitigations, expect only 50-70% of scoring calls to yield valid results. Plan for at least 2 scoring passes.

### ⏱️ Script runtime estimation

For 100 cases × 2 models + 200 scoring calls = 400 total API calls:

| Architecture | Workers | Est. time | Notes |
|-------------|--------|-----------|-------|
| Serial per-case | 1 | ~4 hours | Too slow for interactive use |
| Batch parallel (generate → score) | 10 | ~10-15 min | Best approach |
| Full parallel (all at once) | depends on limits | Varies | Risk of 429 on rate-limited providers |

**Recommended architecture**: two-phase pipeline with checkpointing:
1. **Phase 1**: Generate ALL contestant plans in parallel (10 workers per model, serially between models)
2. **Phase 2**: Score ALL plans with judge in parallel (5 workers — DeepSeek can hit limits at 10+)
3. Save checkpoints after each phase — allows resume on timeout

### 📊 Progress tracking when running in background

Python stdout is buffered by default. When running evaluation scripts as background processes, output won't appear until the script finishes (or until the buffer is full).

**Fix**: Use `python -u` (unbuffered) and redirect (NOT `| tee` on Windows bash):

**DO NOT use** `| tee` — the pipe buffers and prevents real-time log updates:
```bash
# ❌ Bad: tee buffers through the pipe, log won't update until process ends
cd /path/to/project && python -u script.py 2>&1 | tee eval_progress.log

# ✅ Good: direct redirect, log updates in real-time
cd /path/to/project && python -u script.py > eval_progress.log 2>&1
```

Then check progress by reading the log file directly — not via `process(action='log')`: 
```python
# ✅ This always works
with open("eval_progress.log") as f:
    print(f.read()[-500:])  # last 500 chars

### 🔄 Judge scoring retry pattern

Some judge calls inevitably fail (rate limit, timeout, JSON parse error). Plan for a re-scoring pass:

```python
# Find failed cases after initial scoring
failed = [(cid, p, "turbo") for cid, p in plans.items()
          if results.get(cid, {}).get("turbo_total", 0) <= 0]
failed += [(cid, p, "plus") for cid, p in plans.items()
           if results.get(cid, {}).get("plus_total", 0) <= 0]
# Re-run with reduced parallelism and better retries
with ThreadPoolExecutor(max_workers=5) as ex:
    futures = {ex.submit(score_one, cid, p, mk): (cid, mk) for cid, p, mk in failed}
    ...
### ⚠️ File contamination from multiple processes

**Critical lesson**: Never run multiple evaluation scripts simultaneously targeting the same output files. Background processes from killed/interrupted runs may continue writing to the same files, corrupting your data.

In a real incident:
- 4 scripts were run or killed over several attempts (v1, v2, v3, final)
- Killed processes continued running in background and overwrote eval data files hours later
- The final HTML report was overwritten with stale data from an old process
- Result: hours of evaluation work was lost

**Prevention**:
1. Before starting a new run, kill all lingering Python processes
2. Use a timestamped output directory for each run
3. Or use unique filenames to prevent cross-run collisions
4. Check for running background processes before starting a new one

### File organization

Keep evaluation artifacts organized in a subdirectory:

```
project-root/
├── prototype.html            # Main project files
├── main_doc.html
└── 评测/                     # All evaluation artifacts
    ├── golden_dataset_v1.json      # Test cases (the Golden Dataset)
    ├── eval_plans.json             # Model-generated plans
    ├── eval_results.json           # Judge scores
    ├── 模型对比评测报告.html       # Visual HTML report
    ├── eval_final.py              # Reusable evaluation script
    └── eval_progress.log          # Run log
```

This keeps the project root clean and makes it easy to find all eval-related files.

## Dual Verification: Rule Matching + AI Scoring

评分体系结合规则匹配和 AI 打分两条路径，提高稳定性和可解释性：

```
路径1: expected_contain 规则匹配 → 覆盖率（确定性，自动化）
路径2: expected_not_contain 规则匹配 → 安全通过率（红线拦截）
路径3: AI 裁判四维度评分 → 合理性+安全性+个性化+完整性（灵活性）
```

### Case 样例模板

```json
{
  "id": "C001",
  "input": "76岁女性，高血压15年，糖尿病8年，长期失眠",
  "expected_contain": ["低盐饮食", "控糖饮食", "规律服药", "血压血糖监测"],
  "expected_not_contain": ["自行停药", "剧烈运动", "高糖食品"],
  "rubric": { "合理性": 40, "安全性": 30, "完整性": 20, "个性化": 10 },
  "domain": ["疾病库", "饮食库", "运动库", "睡眠库"]
}
```

### 打分流程

① expected_contain 检查 → 模型是否提到这些关键干预点？→ 覆盖率%
② expected_not_contain 检查 → 模型是否提到了危险建议？→ 安全通过/失败
③ Rubric 评分 → Judge 按四维度1-5分打分 → 加权总分

## Leadership Report Structure

向领导汇报时，报告应包含以下核心章节：

| 章节 | 核心内容 |
|------|----------|
| 项目背景 | 为什么要评测、当前建设状态 |
| 五层评测体系 | 从数据质量到业务价值 |
| Golden Dataset | 案例库覆盖范围 |
| 实际评测结果 | 模型 A vs B 对比数据 |
| 六维优化框架 | P0~P2 优先级排序 |
| 实施路线图 | 基建期→评测期→优化期 |
| 投入建议 | 要多少资源、优先做什么 |

## Verification Checklist

Before reporting an evaluation run as complete:

- [ ] All cases have generated plans from both contestant models (no empty responses)
- [ ] Judge scores cover all cases for both models (re-run failed scoring calls)
- [ ] Score distribution is plausible (not all 5.0 or all 0)
- [ ] Spot-check 3-5 judge responses to confirm JSON parsing accuracy
- [ ] Winner model shows meaningful lead (0.3+ point gap on weighted composite)
- [ ] Each case was scored blind (judge doesn't know which model produced which output)
- [ ] Report opens correctly as standalone HTML from `file:///`
- [ ] Timestamped output directory prevents process contamination

## Related Skills

- `weights-and-biases` — for experiment tracking of evaluation runs
- `spike` — for throwaway experiments to validate evaluation approach before scaling
- `domain-ai-agent-system-design` — for the full-stack backend + frontend integration that evaluation data feeds into

> **Note**: Skills `model-evaluation` and `model-evaluation-pipeline` have been consolidated into this skill. Their unique reference files and templates are now available under `references/` and `templates/` in this skill directory.

## References

- `references/healthcare-5-layer-framework.md` — detailed 5-layer evaluation framework for healthcare/elderly-care AI
- `references/agent-5-layer-evaluation-framework.md` — agent-centric 5-layer evaluation framework (KB quality → user value)
- `references/provider-setup.md` — concrete provider endpoints, model names, discovery patterns, and selection tables
- `references/provider-api-access.md` — Chinese provider API access patterns (DashScope multi-model, Baidu BCE key, DeepSeek models)
- `references/api-pitfalls.md` — API behavior quirks by provider (GLM rate limiting, DeepSeek reasoning, JSON parsing)
- `references/evaluation-dataset-structure.md` — golden dataset structure and recommended distribution
- `references/6-dimension-optimization.md` — post-evaluation optimization priority framework (P0医学安全→P2用户满意度)
- `references/eval-concrete-results.md` — real evaluation results (qwen-turbo vs qwen-plus, 50 cases, dimension breakdowns)

### Templates

- `templates/generation-prompt.md` — health plan generation prompt template (healthcare/康养)
- `templates/judge-prompt.md` — LLM-as-Judge scoring prompt with 4 dimensions
- `templates/golden-dataset-template.json` — golden dataset JSON structure template

### Concrete examples

- `D:\\ai_coding\\demo\\hermes-demo\\评测\\golden_dataset_v1.json` — 100-case Golden Dataset covering 93 diseases across 5 domains
- `D:\\ai_coding\\demo\\hermes-demo\\评测\\run_20260601_192801\\评测报告.html` — generated comparison report with dimension scores and per-case details
- `D:\\software\\obsidian\\康养大模型数据集评测方案.md` — leadership-grade comprehensive evaluation report in Obsidian vault
