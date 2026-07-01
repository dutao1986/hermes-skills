# Provider API Access Patterns

## DashScope (阿里百炼) — Single Key, Multiple Models

**Base URL**: `https://dashscope.aliyuncs.com/compatible-mode/v1`
**Auth**: Bearer token (`sk-...`)

One API key provides access to multiple model families:

| Family | Example Models | Status |
|--------|---------------|--------|
| Qwen | `qwen-turbo`, `qwen-plus`, `qwen-max`, `qwen3.6-flash` | ✅ Full access |
| Kimi | `kimi-k2.5`, `kimi-k2.6`, `kimi-k2-thinking` | ✅ Full access |
| DeepSeek | `deepseek-v4-flash`, `deepseek-v4-pro`, `deepseek-r1`, `deepseek-v3` | ✅ Full access |
| GLM (ZHIPU) | `ZHIPU/GLM-5`, `glm-5` | ⚠️ Listed but may need separate subscription |
| MiniMax | Various | ⚠️ May need separate subscription |
| SiliconFlow | Various | ⚠️ May need separate subscription |

**Good for**: Running evaluations with multiple models through one auth mechanism. No rate limiting issues at 10+ concurrent calls.

**Model listing**: `GET /v1/models` with the same auth header. Returns all accessible models.

## Baidu 千帆 — BCE Key to ERNIE

**Base URL**: `https://qianfan.baidubce.com/v2` (OpenAI-compatible)
**Auth**: Bearer token with format `bce-v3/ALTAK-{access_key}/{secret_key}`

Key facts:
- BCE IAM sub-user keys work directly as Bearer tokens at the v2 endpoint
- Do NOT use OAuth token exchange — use the raw `bce-v3/...` string as Bearer
- Model names differ from common aliases:

| Common Name | Actual Model ID | Status |
|-------------|----------------|--------|
| ERNIE 3.5 | `ernie-3.5-8k` | ✅ |
| ERNIE 4.0 | `ernie-4.0-8k` | ✅ |
| ERNIE Speed | `ernie-speed-8k` | ❌ 401 (wrong model name) |
| ERNIE Lite | `ernie-lite-8k` | ❌ 401 |

Test with `ernie-3.5-8k` first — it's the most widely available model.
More advanced models available: `ernie-5.0`, `ernie-x1.1`, `ernie-4.5-turbo-*`.

## DeepSeek Direct API

**Base URL**: `https://api.deepseek.com/v1`
**Auth**: Bearer token (from `DEEPSEEK_API_KEY` in .env)

| Model | Purpose | Note |
|-------|---------|------|
| `deepseek-v4-flash` | Fast generation | Non-reasoning |
| `deepseek-v4-pro` | Strong generation | Reasoning model — `content` is empty, uses `reasoning_content` |
| `deepseek-reasoner` | Judge/scoring | Has BOTH `content` (JSON answer) and `reasoning_content` (chain-of-thought) — best for LLM-as-Judge |

## Recommended Judge Selection

For LLM-as-Judge, non-reasoning models are more reliable than reasoning ones:

| Judge Model | Reliability | Notes |
|-------------|-------------|-------|
| `qwen-plus` | ⭐⭐⭐⭐⭐ | Non-reasoning, always outputs content, fast, no rate limit |
| `deepseek-reasoner` | ⭐⭐⭐⭐ | Good when it works, ~15% failure rate under concurrent load |
| `kimi-k2.5` | ⭐⭐⭐⭐ | Non-reasoning, stable, but less specialized for medical |
| `deepseek-v4-pro` | ⭐⭐ | Content is always empty — unusable as judge |
| `glm-5` | ⭐⭐ | Content is always empty — unusable as judge |
