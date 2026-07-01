# API Pitfalls Discovered During Model Evaluation

## Provider-Specific Behavior

### GLM (z.ai — api.z.ai/api/paas/v4)

| Behavior | Detail |
|----------|--------|
| **Reasoning model** | `glm-5` is a reasoning model — puts full output in `reasoning_content`, leaves `content` empty |
| **Rate limiting** | Very aggressive 429 errors. Even 3 parallel threads trigger rate limits. Single calls work fine (~5s). |
| **Available models** | `glm-4.5-air` (light), `glm-4.7`, `glm-5` (reasoning), `glm-5-turbo`, `glm-5.1` |
| **Key format** | `{id}.{secret}` format (e.g., `4e58a7ed...f8.OmNajMa...t7`) |

**Lesson**: For GLM in parallel evaluation, use max 1-2 workers with 1s delay between calls, or avoid GLM entirely for bulk generation.

### DeepSeek (api.deepseek.com/v1)

| Behavior | Detail |
|----------|--------|
| **`deepseek-reasoner`** | Returns final answer in `content`, reasoning chain in `reasoning_content` — opposite of GLM |
| **Model alias** | `deepseek-reasoner` routes to `deepseek-v4-flash` with reasoning enabled (API lists only v4-flash and v4-pro) |
| **Temperature** | Keep at 0.1 for judge/scoring tasks for more deterministic output |
| **Rate limits** | Handles 10+ parallel calls without issue |

### Qwen (DashScope — dashscope.aliyuncs.com/compatible-mode/v1)

| Behavior | Detail |
|----------|--------|
| **Stability** | Very stable — handles 10+ concurrent calls with ~1.7-3s response time |
| **Models** | `qwen-turbo` (fast/cheap), `qwen-plus` (standard), `qwen-max` (top), `qwen3.6-flash` (new gen) |
| **Key format** | Standard `sk-xxx` OpenAI-compatible |
| **Content field** | Standard — `content` contains the full response |

## Reasoning Model Content Field Matrix

| Provider | Model Name | content | reasoning_content |
|----------|-----------|---------|-------------------|
| DeepSeek | deepseek-reasoner | ✅ Final answer | ✅ Chain-of-thought |
| Zhipu | glm-5 | ❌ Empty | ✅ Full response |
| Qwen | qwen-turbo/plus/max | ✅ Full response | ❌ Not present |

**Universal fix**: `content = message.get("content","") or message.get("reasoning_content","")`

## Judge Scoring JSON Parsing

`deepseek-reasoner` occasionally outputs extra text before the JSON. Solutions:
1. Regex extraction: `r'\{[^{}]*\}'` — catches most cases
2. Temperature 0.1 — more deterministic output
3. Some cases still fail (~79% success rate observed) — need a more robust parser

## Background Process Execution

When running long evaluation scripts:
```bash
python -u evaluate.py 2>&1 | tee progress.log
```
- `-u` disables Python's stdout buffering
- `tee` writes to file AND displays in terminal
- Check `progress.log` for real-time progress even if process tool shows empty output
