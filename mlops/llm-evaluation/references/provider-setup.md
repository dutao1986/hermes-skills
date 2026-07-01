# Provider Setup for LLM Evaluation

This file documents known-working provider configurations for the evaluation pipeline.
API keys are set in `.env` and read by the evaluation script at runtime. Endpoints
and model names below are provider-invariant (they work for anyone with valid keys).

## DeepSeek

| Field | Value |
|-------|-------|
| Base URL | `https://api.deepseek.com/v1` |
| Env var | `DEEPSEEK_API_KEY` |
| Auth header | `Authorization: Bearer <key>` |

### Known-working models

| Model name | Type | Use case |
|------------|------|----------|
| `deepseek-v4-flash` | Fast, lightweight | Contestant (weaker) |
| `deepseek-chat` | Standard V3 | Contestant |
| `deepseek-reasoner` | Reasoning (R1) | **Judge** — returns both `content` (final JSON) and `reasoning_content` (thinking chain) |

### Reasoning model behavior

DeepSeek Reasoner returns output in BOTH fields:
- `content` = the final answer (what you want for judging — parse JSON from here)
- `reasoning_content` = the chain-of-thought (useful for audit, but skip for scoring)

Use the `content` field directly. Do NOT fall back to `reasoning_content` for scoring — that's the thinking trace, not the scored output.

### Discovery

```bash
curl -s https://api.deepseek.com/v1/models \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY"
```
```

## Qwen (DashScope — Alibaba Cloud)

| Field | Value |
|-------|-------|
| Base URL | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Env var | `QWEN_API_KEY` |
| Auth header | `Authorization: Bearer <key>` |
| Key format | `sk-...` (OpenAI-compatible format) |

### Known-working models

| Model name | Type | Use case |
|------------|------|----------|
| `qwen-turbo` | Lightweight, fast | **Contestant (weaker)** — good for showing score gap |
| `qwen-plus` | Full-capability | **Contestant (stronger)** — Chinese knowledge solid |
| `qwen-max` | Flagship | Contestant (strongest) |
| `qwen3.6-flash` | Latest fast model | Contestant |
| `qwen3.6-plus` | Latest mid-tier | Contestant |
| `qwen3-max` | Latest flagship | Judge or strong contestant |
| `qwq-plus` | Reasoning model | Judge alternative |
| `qwen-long` | Long context | Specialized |

### Discovery

List all accessible models:

```bash
curl -s https://dashscope.aliyuncs.com/compatible-mode/v1/models \
  -H "Authorization: Bearer $QWEN_API_KEY"
```

### Note: cross-provider access

The DashScope endpoint also lists models from other providers (GLM, Kimi,
MiniMax, DeepSeek) in its catalog, but **cannot call them** — they require
their own API keys and endpoints. Only `qwen-*` models work through DashScope.

## Model Selection Strategy for Comparison

### Picking two contestants with meaningful gaps

| If you have access to | Weak contestant | Strong contestant | Expected gap |
|------------------------|-----------------|-------------------|--------------|
| Qwen only | `qwen-turbo` | `qwen-plus` | 1.0–1.5 points |
| DeepSeek only | `deepseek-v4-flash` | `deepseek-chat` | 0.5–1.0 points |
| Qwen + DeepSeek | `qwen-turbo` | `deepseek-chat` | 1.0+ points |
| Qwen + DeepSeek R1 judge | `qwen-turbo` | `qwen-plus` | 1.0–1.5 points |

### Judge model priority

1. **DeepSeek Reasoning models** (`deepseek-reasoner`) — has `reasoning_content`
   in response, gives transparent scoring rationale. Best choice if available.
2. **Qwen reasoning models** (`qwq-plus`, `qvq-plus`) — also has chain-of-thought.
3. **Flagship models** (`qwen-max`, `qwen3-max`) — no explicit reasoning chain
   but strongest overall comprehension.

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| `401 invalid_api_key` | Wrong endpoint or expired key | Check base URL matches the provider |
| `400 Required body invalid` | JSON malformed in shell | Use single-line JSON or write to file first |
| Model listed but `400` on call | Cross-provider listing, not callable | Verify model name in actual API docs |
| `model` field returned differs from request | API routing alias | Use the model name from the response for consistency |

## GLM (ZhipuAI via z.ai)

| Field | Value |
|-------|-------|
| Base URL | `https://api.z.ai/api/paas/v4` |
| Env var | `GLM_API_KEY` |
| Auth header | `Authorization: Bearer <key>` |
| Key format | `xxx.yyy` (two-part key with dot) |

### Known-working models

| Model name | Type | Reasoning model | Use case |
|------------|------|:-:|---------|
| `glm-4.5` / `glm-4.5-air` | Older, lightweight | ❌ | Weak contestant |
| `glm-4.7` | Mid-tier | ❌ | Contestant |
| `glm-5` | Flagship | ✅ | Contestant (strong) |
| `glm-5-turbo` | Turbo version | ? | Contestant |
| `glm-5.1` | Latest | ✅ | Strong contestant / Judge |

### 🚨 GLM-5 reasoning model behavior

GLM-5 and GLM-5.1 are **reasoning models** — their output goes to `reasoning_content`
instead of `content`. The `content` field is returned **empty**.

```python
# GLM-5 response structure:
message = {
    "content": "",                          # ← EMPTY
    "reasoning_content": "实际输出内容在这里..."  # ← Full output
}
```

**Fix**: When calling GLM-5/5.1, always use `content or reasoning_content`:
```python
output = message.get("content", "") or message.get("reasoning_content", "")
```

Older GLM models (glm-4.x) use the standard `content` field and do NOT have
`reasoning_content`.

### 🚦 Rate limiting

z.ai rate limiting is **extremely aggressive**:
- Even single concurrent calls can get HTTP 429
- 10 parallel workers will almost all fail
- 5 retries with exponential backoff (10s, 20s, 30s, 40s, 50s) still may fail

**Strategy**: Use max 1-2 parallel workers with a threading lock to enforce 1s
minimum gap between calls:

```python
_glm_lock = threading.Lock()
_glm_last_call = 0

def call_glm_safe(messages, **kwargs):
    global _glm_last_call
    with _glm_lock:
        now = time.time()
        if now - _glm_last_call < 1.0:
            time.sleep(1.0 - (now - _glm_last_call))
        _glm_last_call = time.time()
    return call_api(GLM_URL, GLM_API_KEY, model, messages, retries=5, **kwargs)
```

### Discovery

```bash
curl -s https://api.z.ai/api/paas/v4/models \
  -H "Authorization: Bearer $GLM_API_KEY"
```
