# Douyin Video Download — Session Debug Log

Encountered during download of `douyin.com/video/7653790596447866147` (厨娘小满掌家记3~7合集, 27:38 AI漫剧).

## Cookie Format

Cookies stored in Obsidian vault as semicolon-separated `key=value` string (~5939 chars, 64 entries). Key cookies include:
- `passport_csrf_token`, `passport_mfa_token`, `passport_assist_user` — auth
- `sessionid`, `uid_tt`, `sid_tt` — session
- `odin` data (user_id, user_type, user_unique_id) in SSR

## Camofox Workflow (Verfied Working)

```
1. POST /tabs {userId, sessionKey, url: "https://www.douyin.com"}
   → tabId returned
2. Wait 2s
3. POST /sessions/:userId/cookies {cookies: [{name, value, domain, path}]}
   → {ok: true, count: 64}
4. POST /tabs/:tabId/navigate {userId, url: "https://www.douyin.com/video/7653790596447866147"}
   → {ok: true, url: "...", refsAvailable: false}
5. Wait 10-15s for player
6. POST /tabs/:tabId/evaluate {userId, expression: "document.querySelector('video')?.src"}
   → "blob:https://www.douyin.com/e2ab60e7-..."
```

## API Attempts

### yt-dlp with --cookies (FAILED)
```bash
python -m yt_dlp --cookies douyin_cookies.txt "https://www.douyin.com/video/7653790596447866147"
→ WARNING: Failed to parse JSON: Expecting value... line 1 column 1
→ ERROR: Fresh cookies (not necessarily logged in) are needed
```
Root cause: yt-dlp's Douyin extractor sends request to Douyin API; even with correct cookies, the response is HTML (login page/captcha) not JSON. Cookies may need specific `secure`/`httpOnly` flags.

### Direct API Call (FAILED)
```python
GET /aweme/v1/web/aweme/detail/?aweme_id=7653790596447866147
→ empty response (not JSON)
GET /web/api/v2/aweme/iteminfo/?item_ids=7653790596447866147
→ {"status_code": 11110, "status_msg": "encrypt_data_miss"}
```
Douyin's web API requires X-Argus/X-Gorgon signatures. Cannot call directly from Python without reverse-engineering the signing algorithm.

### Camofox page evaluate (WORKED)
```javascript
// Video element info:
{video: {src: "blob:https://www.douyin.com/...", duration: 1658.392}}

// Page contains URL-encoded SSR data in:
self.__pace_f.push([1, "...URL_ENCODED_JSON..."])
// Decoded JSON (~191KB) contains app config, user info, page data
// But play_addr/video_info may be in later chunks or fetched lazily
```

## SSR Data Structure

The decoded PACE data is a serialized JSON structure with fields:
- `app.searchProps` — browser info, theme
- `app.odin` — user_id, user_type, user_unique_id (confirms login)
- `app.pathname` — `/video/7653790596447866147`
- `app.ua` — Firefox UA string (Camoufox)

Video-specific data (`play_addr`, `url_list`, `bit_rate`) was NOT found in the initial SSR payload — likely lazy-loaded by the xgplayer after mounting.

## Player Detection

Douyin PC web uses **xgplayer** (西瓜播放器). Detected JS bundles:
- `player-0.cd2de33f.js` through `player-12.6f182c50.js` (~2.5MB total)
- `xgplayer.1cb02181.js`

## Recommendation

For reliable Douyin downloads:
1. **Preferred**: Use Camofox to load page, inject cookies, wait for player, then extract video URL from network requests
2. **Alternative**: Use a dedicated Douyin downloader like `lux` (Go) or You-Get
3. **Manual fallback**: Open page in Camofox with VNC, use browser's Save-As on the video element
