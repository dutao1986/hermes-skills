---
name: video-download
description: "Download videos from Chinese video sites (Douyin/TikTok, Bilibili, Kuaishou, etc.) using browser automation, yt-dlp, and cookie injection."
version: 1.0.0
author: user
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [video, download, douyin, tiktok, bilibili, yt-dlp, camofox]
    related_skills: [camofox-browser]
---

# Video Download

Download videos from Chinese video platforms (抖音/Douyin, Bilibili, etc.) using multiple approaches. Best results use Camofox browser for cookie injection + authentication.

## Approach Comparison

| Approach | Douyin | Bilibili | Auth Needed | Stability |
|----------|--------|----------|-------------|-----------|
| **yt-dlp + cookies** | ⚠️ Tricky cookie format | ✅ Works well | Yes (login) | Medium |
| **Camofox + cookie injection + JS extraction** | ✅ Verified working | ✅ | Yes (cookies) | High |
| **yt-dlp --cookies-from-browser** | ✅ With logged-in browser | ✅ | Yes (login) | High |

## Prerequisites

- **Camofox browser** (`D:\software\camofox-browser`, port 9377) — see `camofox-browser` skill
- **yt-dlp** — `pip install yt-dlp` (run as `python -m yt_dlp` if not on PATH)
- **Cookies** — from Obsidian note, browser export, or Camofox session

## Key Workflow: Camofox + Cookie Injection

This is the most reliable approach for sites with anti-crawling (Douyin, etc.).

### 1. Check/Start Camofox

```bash
curl -s http://localhost:9377/health
# If not running:
cd /d/software/camofox-browser && npm start  # background
# Wait for browserConnected: true
```

### 2. Inject Cookies

Cookies are typically stored in Obsidian vault as semicolon-separated `key=value` string. Parse and inject:

```python
pairs = cookie_str.split(';')
cookie_list = []
for pair in pairs:
    pair = pair.strip()
    if not pair or '=' not in pair:
        continue
    name, value = pair.split('=', 1)
    cookie_list.append({"name": name.strip(), "value": value.strip(), "domain": ".douyin.com", "path": "/"})

# POST /sessions/:userId/cookies with {"cookies": cookie_list}
```

### 3. Create Tab & Navigate

```python
# POST /tabs {"userId": "douyin", "sessionKey": "dl1", "url": "https://www.douyin.com"}
# Wait for page load (~8s)
# POST /tabs/:tabId/navigate {"userId": "douyin", "url": "https://www.douyin.com/video/VIDEO_ID"}
# Wait for video player (~10s)
```

### 4. Extract Video Info

```python
# POST /tabs/:tabId/evaluate {"userId": USER_ID, "expression": "JS_CODE"}

# Check video element:
# document.querySelector('video') → src, duration, currentSrc

# Get page title:
# document.title

# Extract SSR data (Douyin uses PACE framework with URL-encoded JSON):
# document.querySelectorAll('script') → find self.__pace_f.push calls
```

### 5. Download

Use the Camofox session cookies with yt-dlp, or try direct download from extracted video URL.

## yt-dlp Integration

yt-dlp supports Douyin natively (`[Douyin]` extractor):

```bash
python -m yt_dlp --cookies cookies.txt -o "C:\Users\86158\Desktop\%(title)s.%(ext)s" \
  -f "bestvideo+bestaudio" --merge-output-format mp4 \
  "https://www.douyin.com/video/VIDEO_ID"
```

### Cookie File Format (Netscape)

yt-dlp expects Netscape-format cookie files:

```
# Netscape HTTP Cookie File
.domain.com\tTRUE\t/\tFALSE\texpiry_timestamp\tname\tvalue
```

- Domain must start with dot (`.douyin.com`)
- Fields tab-separated: domain, flag(TRUE), path, secure(FALSE), expiry(unix_ts), name, value
- Set expiry far in future (e.g. `1893456000`)

## Pitfalls & Known Issues

### Douyin-Specific

1. **yt-dlp cookie validation** — Even with valid cookies, yt-dlp may reject them with "Fresh cookies needed". The Douyin extractor sends a request that returns HTML (not JSON) when cookies aren't in the exact expected format. Workaround: use Camofox for extraction instead.

2. **Douyin API requires X-Argus** — Direct API calls to `aweme/v1/web/aweme/detail/` return `encrypt_data_miss` without the X-Argus signature header. Cannot be easily bypassed.

3. **Blob/MediaSource URLs** — The `<video>` element uses `blob:` URLs via MediaSource. These can't be fetched directly. Need to find the original stream URL from SSR data or network interception.

4. **SSR data extraction** — Douyin uses PACE framework. Video data is URL-encoded in `self.__pace_f.push()` calls. Extract via `decodeURIComponent()`. The data contains `play_addr` structures with CDN URLs.

### General

5. **Cookies expire** — Douyin cookies are short-lived. Refresh via browser login before each session.

6. **Camofox session isolation** — Use a separate `userId` for each download task to avoid cross-contamination.

7. **Give page time to load** — Douyin pages need 8-15s to fully render the video player. Poll for `document.querySelector('video')` before extracting.
