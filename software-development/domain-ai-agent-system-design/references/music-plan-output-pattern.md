# Music + Plan Output Pattern

> How to query the music library from treatment plan `music_ids`, and generate playable output for the user.

## Query Pattern

When a treatment plan references music via `music_ids` (comma-separated string), query the music library table:

```sql
SELECT music_id, music_name, composer, tempo, sleep_phase_target,
       effect_mechanism, music_type
FROM dim_ec_elder_sleep_music
WHERE music_id IN ('M001','M003','M017')
ORDER BY FIELD(music_id, 'M001','M003','M017');  -- preserve plan's order
```

## Display Format

Render below each treatment plan card, not as a separate section:

```html
🎵 推荐音乐（基于方案库关联）：
  · 月光奏鸣曲（贝多芬 · BPM 65 · 入睡期）
    {{effect_mechanism}}
    🔗 试听
  · 摇篮曲（勃拉姆斯 · BPM 70 · 入睡期）
    🔗 试听
```

## Playable Link Strategy

Music tables typically have no URL/audio file column. Choose based on your phase:

| Strategy | When | How |
|----------|------|-----|
| **Auto-search link** | Demo/Prototype | Construct search URL from `music_name + composer` |
| **DB URL field** | Production | Add `url` column, populate with YouTube/B站/audio links |
| **Local mp3 files** | Offline demo | Download to `assets/music/`, use relative `file://` paths |

### Auto-search Link Construction (Demo Default)

```javascript
function getMusicSearchUrl(name, composer) {
  const q = encodeURIComponent(`${name} ${composer} 助眠 睡眠音乐`);
  return `https://www.youtube.com/results?search_query=${q}`;
}
```

For Chinese platforms:
```javascript
function getBiliSearchUrl(name, composer) {
  const q = encodeURIComponent(`${name} ${composer} 助眠`);
  return `https://search.bilibili.com/all?keyword=${q}`;
}
```

### In-Page Audio Playback (DB-URL Pattern)

When the music table has a `local_play_url` or equivalent column containing direct mp3/audio file URLs, render a click-to-play button with an inline `<audio>` element instead of an external search link.

**Frontend implementation (add hidden `<audio>` to page, toggle on click):**

```html
<!-- Hidden audio player at page bottom -->
<audio id="musicPlayer" controls
  style="position:fixed;bottom:20px;right:20px;width:280px;z-index:999;display:none;">
</audio>

<!-- Play button per music item -->
<button onclick="playMusic('${url}', '${name}')">▶ 播放</button>
```

```javascript
function playMusic(url, name) {
  const player = document.getElementById('musicPlayer');
  player.src = url;
  player.style.display = 'block';
  player.play();
}

// Hide player when track ends
document.addEventListener('DOMContentLoaded', function() {
  document.getElementById('musicPlayer')
    .addEventListener('ended', function() { this.style.display = 'none'; });
});
```

**Server requirement:** The audio URL must be served with CORS headers (or same-origin). For local demo servers, add `Access-Control-Allow-Origin: *` to the file server config.

**When to use this pattern instead of search links:**

| Situation | Recommendation |
|-----------|---------------|
| DB has `local_play_url` column with mp3 paths | ✅ In-page playback |
| Audio files on a local network server | ✅ In-page playback |
| No URL column, only music name | ❌ Fall back to auto-search link |
| External streaming service (YouTube/B站/Spotify) | ❌ Fall back to auto-search link or embed |

## Contraindication Crossover

Music may have its own contraindications (e.g., "耳鸣者慎用低频音乐"). These should be noted inline:

```
🎵 推荐音乐：
  · 月光奏鸣曲（贝多芬）
    ⚠️ 注意：耳鸣者慎用低频音乐
```

## Music Filtering Rules

From the music table's SQL comments, these screening rules apply per user:

| Dimension | Example | Rule |
|-----------|---------|------|
| Cultural preference | 喜不喜欢中国传统音乐 | Prefer M045-M060 (五行/民乐) vs M001-M030 (Western) |
| Tinnitus/ear condition | 有耳鸣 | 剔除强低频轰炸类 |
| Hearing aid / device | 需听呼叫器 | 禁用整夜耳机；单首≤30分钟 |
| Playlist max | — | 最多3首 |

## End-to-End Flow

```text
Treatment plan retrieved (e.g. P002)
  → music_ids = "M001,M003,M017,M020"
  → Query music table for M001,M003,M017,M020
  → Apply user preference filters
  → Generate display with playable links
  → Show inline below plan card
```
