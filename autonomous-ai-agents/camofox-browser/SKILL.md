---
name: camofox-browser
title: Camofox Browser
description: Operate the Camofox Browser (camofox-browser) — a Firefox-based anti-detection headless browser server for AI agents. Start, navigate, interact, run JS, inject cookies, bypass Cloudflare.
tags:
  - browser
  - automation
  - anti-detection
  - camouflage
  - firefox
trigger: when the user mentions camofox-browser, camofox, comfox, or asks to use an anti-detection headless browser
---

# Camofox Browser Skill

Camofox Browser is a Firefox-based anti-detection headless browser server running at `http://localhost:9377`. Uses the Camoufox engine to bypass bot detection (Cloudflare, Google CAPTCHA, etc.).

## Installation Directory

`D:\software\camofox-browser\`

## Starting & Stopping

### Start (correct way)
```bash
cd /d/software/camofox-browser && npm start
```
- Use `terminal(background=true)` — it's a long-lived server.
- **DO NOT** use `node server.js` directly — it crashes with "stdin is not a tty" in Hermes sessions.

### Verify running
```bash
curl -s http://localhost:9377/health
```
Expected: `{"ok":true,"engine":"camoufox",...}`

### Kill old process (port in use)
```bash
# Windows (from git-bash)
taskkill //F //PID <pid>

# Or find PID first
netstat -ano | grep 9377 | grep LISTEN
```

## First-Time Setup

If the Firefox binary isn't downloaded yet:
```bash
cd /d/software/camofox-browser && npx camoufox fetch
```
- Downloads to `C:\Users\<user>\AppData\Local\camoufox\camoufox\Cache\`
- Potential pitfall: GitHub API returns 403 (rate limited). In that case, check if files are already partially downloaded in the Cache directory — you may only need to create a `version.json`.
- Version info in `Cache/version.json` should look like: `{"version":"135.0.1","release":"beta.24"}`

## Core API Reference

Base URL: `http://localhost:9377`

### Create a tab
```bash
curl -s -X POST http://localhost:9377/tabs \
  -H "Content-Type: application/json" \
  -d '{"userId": "agent1", "sessionKey": "task-name", "url": "https://example.com"}'
```
Returns: `{"tabId": "uuid", "url": "..."}`

### Navigate
```bash
curl -s -X POST http://localhost:9377/tabs/:tabId/navigate \
  -H "Content-Type: application/json" \
  -d '{"userId": "agent1", "url": "https://new-url.com"}'
```

### Get page snapshot (accessibility tree)
```bash
curl -s "http://localhost:9377/tabs/:tabId/snapshot?userId=agent1"
# Full snapshot:
curl -s "http://localhost:9377/tabs/:tabId/snapshot?userId=agent1&full=true"
```

### Click element
```bash
curl -s -X POST http://localhost:9377/tabs/:tabId/click \
  -H "Content-Type: application/json" \
  -d '{"userId": "agent1", "ref": "e1"}'
```

### Type text
```bash
curl -s -X POST http://localhost:9377/tabs/:tabId/type \
  -H "Content-Type: application/json" \
  -d '{"userId": "agent1", "ref": "e2", "text": "hello"}'
```

### Execute JavaScript in page
```bash
# Write expression to a JSON file first (to avoid shell escaping issues)
echo '{"userId": "agent1", "expression": "document.title"}' > /path/to/eval.json
curl -s -X POST "http://localhost:9377/tabs/:tabId/evaluate" \
  -H "Content-Type: application/json" \
  -d @/path/to/eval.json
```
Returns: `{"ok":true,"result":"..."}`

### Screenshot
```bash
curl -s "http://localhost:9377/tabs/:tabId/screenshot?userId=agent1" -o /tmp/screenshot.png
```

### Get page images/links
```bash
curl -s "http://localhost:9377/tabs/:tabId/images?userId=agent1"
curl -s "http://localhost:9377/tabs/:tabId/links?userId=agent1"
```

### Inject cookies (for authenticated browsing)

Use this when the user is already logged into a website and exports their cookies. Inject into camofox to access authenticated pages.

**Cookie format** (Playwright cookie spec):
```json
{"name": "session", "value": "abc123", "domain": ".example.com", "path": "/"}
```

**Multi-tenant sites (e.g. Feishu/Lark)** need two domain entries per cookie:
- `".feishu.cn"` for the root domain
- `"specific-tenant.feishu.cn"` for the subdomain

**Parsing from browser export** — cookies come as `key=value; key2=value2` string. Use a Python script (via `execute_code` tool) to parse and write the payload file:
```python
import json
from hermes_tools import write_file

cookie_str = "name=val; name2=val2"
cookies = []
for item in cookie_str.split(";"):
    item = item.strip()
    if "=" in item:
        k, v = item.split("=", 1)
        if v in ("undefined", ""):
            continue
        cookies.append({"name": k, "value": v, "domain": ".target.com", "path": "/"})
        cookies.append({"name": k, "value": v, "domain": "sub.target.com", "path": "/"})

write_file("/path/to/payload.json", json.dumps({"cookies": cookies}))
```

**Inject**:
```bash
curl -s -X POST http://localhost:9377/sessions/:userId/cookies \
  -H "Content-Type: application/json" \
  -d @/path/to/payload.json
```
Returns `{"ok":true,"userId":"...","count":N}`. Then navigate to the protected page — if cookies are valid, it loads without login redirect.

**Persistence note**: The `persistence` plugin saves cookies between tab creations for the same `userId`. One injection may persist across multiple navigation calls.

### Close tab
```bash
curl -s -X DELETE "http://localhost:9377/tabs/:tabId?userId=agent1"
```

## Known Anti-Detection Capabilities

- **Cloudflare challenge**: Passes automatically — real Firefox fingerprint + anti-detection.
- **Google CAPTCHA**: Documented to bypass (see AGENTS.md).
- **Bot detection**: Avoided via Camoufox engine (spoofed user-agent, canvas, WebGL, fonts, etc.).

## Common Pitfalls

1. **"port in use"**: Previous process wasn't killed. Use `taskkill //F //PID` before restart.
2. **"manifest.json is missing"**: The `addons/UBO/` directory needs a minimal manifest.json. Create one if missing.
3. **GitHub API 403**: Prevents `camoufox fetch`. Check Cache/ directory for existing files before retrying.
4. **Shell escaping**: JS expressions with special chars must be written to a JSON file and passed via `-d @file.json`.
5. **Tab ID expires**: Tabs auto-clean after 30 min of inactivity. Create a fresh one if you get "Tab not found".
6. **sessionKey required**: Newer API requires both userId AND sessionKey in tab creation. Without sessionKey returns 400.
7. **about:blank blocked**: Only http/https URLs accepted. about:blank returns Blocked URL scheme.
8. **JS context lost on navigation**: Full page reload destroys injected JS. Use SPA routing or inject after navigation.
9. **SSR data extraction**: Inline script tags with JSON can be read via textContent. URL-encoded JSON needs decodeURIComponent. React Server Components use self.__pace_f.push with JS-escaped strings.
10. **Blob video URLs**: Video src may show blob:https:// (MediaSource). Actual stream URL is not in DOM or JS heap.

## Network Interception (API response capture)

JS-level interception (overriding fetch/XHR) has limitations:
- After navigation: works for subsequent requests only
- Full navigation destroys interceptor
- SPA routing via history.pushState preserves context but may not trigger data fetching
- Reliable approach: inject interceptor, then use SPA links to navigate

See references/douyin-download.md for a worked example.

## User Environment

- Host: Windows 10, git-bash
- Installation: `D:\software\camofox-browser\`
- Port: 9377
- Plugins enabled: persistence, youtube
- Plugin disabled: vnc
