---
name: chinese-media-download
description: "Download videos from Chinese social media platforms (Douyin, Bilibili, Kuaishou) using yt-dlp, Camofox browser, or dedicated tools like lux/you-get. Covers cookie auth, anti-crawling bypass, and proxy handling."
version: 1.0.0
author: user
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [douyin, bilibili, video-download, chinese-media, anti-crawling, cookie-auth]
    related_skills: [camofox-browser, audio-transcription]
---

# Chinese Media Video Download

Download videos from Chinese social media and video platforms (抖音/Douyin, 哔哩哔哩/Bilibili, 快手/Kuaishou, 小红书/Xiaohongshu).

## Strategy Hierarchy

Always try in this order:

1. **yt-dlp** (native extractor)
2. **Camofox browser + cookie injection** (for platforms requiring JS challenge)
3. **Dedicated tools** (lux, you-get, platform-specific CLI)

## Step 1: Try yt-dlp

```bash
# Basic
yt-dlp "https://www.douyin.com/video/VIDEO_ID"

# With cookies (Netscape format file)
yt-dlp --cookies cookies.txt "URL"

# With cookie header (when Netscape format fails)
yt-dlp --add-header "Cookie:key=val; key2=val2" "URL"

# Bypass proxy (v2rayN etc. interfere with Chinese CDNs)
yt-dlp --proxy "" "URL"

# With full browser headers
yt-dlp \
  --add-header "User-Agent:Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:135.0) Gecko/20100101 Firefox/135.0" \
  --add-header "Referer:https://www.douyin.com/" \
  --cookies cookies.txt \
  "URL"
```

### Known Limitations

| Platform | yt-dlp Status | Issue |
|----------|--------------|-------|
| **Douyin** | ❌ Needs X-Argus signature | Extractor: `tiktok.py` line 1483: `TODO: Run verification challenge code` |
| **Bilibili** | ✅ Generally works | May need cookies for higher resolution |
| **Kuaishou** | ⚠️ Partial | Some formats work, some need signature |

### Cookie Format for yt-dlp

yt-dlp expects **Netscape format** cookies:
```
.domain.com	TRUE	/	FALSE	1893456000	name	value
```

Conversion from semicolon-separated format (`key=val; key2=val2`):
```python
pairs = cookie_str.split(';')
lines = ["# Netscape HTTP Cookie File"]
for pair in pairs:
    if '=' not in pair: continue
    name, value = pair.split('=', 1)
    lines.append(f".douyin.com\tTRUE\t/\tFALSE\t1893456000\t{name}\t{value}")
```

**Important**: yt-dlp's Douyin extractor checks for `s_v_web_id` cookie. If present but API still fails, the issue is the missing X-Argus signature, not expired cookies.

## Step 2: Camofox Browser (for signature-dependent platforms)

When yt-dlp fails due to platform anti-crawling (X-Argus, X-Gorgon, etc.):

1. Start Camofox (`cd D:/software/camofox-browser && npm start`)
2. Create tab with userId + sessionKey: `POST /tabs`
3. Inject cookies: `POST /sessions/{userId}/cookies {"cookies": [...]}`
4. Navigate to video page: `POST /tabs/{tabId}/navigate`
5. Video plays in browser (via MediaSource blob URL)
6. Extract actual download URL manually via DevTools Network tab
7. Or try alternative tools

**Note**: The actual video stream URL is not directly extractable from DOM/JS for platforms using MediaSource + encrypted streaming. See `camofox-browser skill > references/douyin-download.md` for details.

## Step 3: Dedicated Tools

| Tool | URL | Best For |
|------|-----|----------|
| **lux** | github.com/iawia002/lux | Douyin, Bilibili, many Chinese sites. Go binary, single exe |
| **you-get** | github.com/soimort/you-get | Bilibili, YouTube, Chinese video sites. Python package |
| **KrillinAI** | github.com/krillinai/KrillinAI | Full pipeline: download + transcribe + translate + TTS. 100+ languages |
| **BBDown** | github.com/nilaoda/BBDown | Bilibili-specific, high quality |

### Using lux

```bash
# Download from releases page (Windows exe)
lux -c cookies.txt "https://www.douyin.com/video/..."

# Or with cookie string
lux -H "Cookie: key=val; key2=val2" "URL"
```

## v2rayN Proxy Issue

This user's environment uses v2rayN (shadow socks / VMess) at `127.0.0.1:10808`. System-wide proxy affects:

- **yt-dlp**: Picks up proxy automatically from environment. Use `--proxy ""` to bypass.
- **Camofox**: Browser ignores system proxy (uses Firefox's own proxy settings, which are none by default). Works fine.
- **Python requests**: Inherits proxy from `HTTP_PROXY`/`HTTPS_PROXY` env vars. Check with `os.environ.get('HTTP_PROXY')`.

If downloads fail with connection errors, disable the proxy or bypass it per-tool.

## Cookie Source & Management

Cookies for Douyin are stored in Obsidian vault:
`D:\software\obsidian\爬虫\抖音-常见组件.md`

Format: semicolon-separated `key=value` pairs (65+ entries).
Key cookies needed:
- `s_v_web_id` — required by yt-dlp for extractor check
- `passport_*` — session authentication
- `d_ticket` — anti-crawling ticket
- `odin.user_id` — user identification

**Refresh**: When cookies expire, re-export from browser session (login to douyin.com, export cookies).

## Obsidian Note Template for Video Download Config

```markdown
---
title: Platform-常见组件
description: Download config for Platform
---

下载到桌面：
质量要求 — 最高画质、无水印

url:
https://www.platform.com/video/VIDEO_ID

cookie:
key1=value1; key2=value2; ...
```
