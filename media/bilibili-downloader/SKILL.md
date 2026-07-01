---
name: bilibili-downloader
title: Bilibili Video Downloader
description: Download Bilibili videos with optional cookie auth. Auto-detects Python/yt-dlp/ffmpeg, prompts to install if missing. Supports custom output directory.
tags:
  - download
  - video
  - bilibili
  - yt-dlp
  - cookies
trigger: when the user asks to download a Bilibili video, provides a Bilibili URL, or mentions wanting to save a B站 video
---

# Bilibili Video Downloader

Downloads Bilibili videos using yt-dlp with optional cookie authentication. Works on any machine — auto-detects dependencies instead of assuming fixed paths.

## Parameters

| Parameter | Required | Default | Description |
|---|---|---|---|
| `url` | ✅ | — | Bilibili video/bangumi URL (e.g. `https://www.bilibili.com/video/BV...` or `https://www.bilibili.com/bangumi/play/ep...`) |
| `cookies` | ❌ | None | Browser cookie string (e.g. `SESSDATA=xxx; DedeUserID=xxx`). Without this, only 480p available. |
| `output` | ❌ | User's Desktop | Output directory (e.g. `D:\downloads`, `C:\Users\xxx\Videos`). **Must be a Windows absolute path.** |

## Workflow

### Step 1: Environment Check

Before downloading, run a full environment check. Do NOT skip this step.

```python
import shutil, subprocess, sys

# 1. Find Python with yt-dlp
def find_python_with_ytdlp():
    """Try common Python locations and check if yt-dlp is importable."""
    candidates = []
    # Check current Python
    candidates.append(sys.executable)
    # Check PATH
    which_python = shutil.which("python") or shutil.which("python3")
    if which_python:
        candidates.append(which_python)
    # Check common Windows paths
    import os
    for p in [
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe"),
        os.path.expandvars(r"%ProgramFiles%\Python*\python.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Python*\python.exe"),
    ]:
        if os.path.exists(p):
            candidates.append(p)

    for py in candidates:
        try:
            r = subprocess.run([py, "-c", "import yt_dlp; print(yt_dlp.__version__)"],
                               capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                return py, r.stdout.strip()
        except:
            continue
    return None, None

# 2. Find ffmpeg
def find_ffmpeg():
    ff = shutil.which("ffmpeg")
    if ff:
        return ff
    # Check Common paths
    for p in [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        os.path.expandvars(r"%ProgramFiles%\ffmpeg\bin\ffmpeg.exe"),
    ]:
        if os.path.exists(p):
            return p
    return None

# 3. Report results
python_path, yt_dlp_ver = find_python_with_ytdlp()
ffmpeg_path = find_ffmpeg()

results = {
    "python": python_path,
    "yt-dlp": yt_dlp_ver,
    "ffmpeg": ffmpeg_path,
}
```

Report results to the user in this format:

```
╔══ 环境检查 ═══════════════════╗
║ Python:   ✓ C:\...\python.exe ║ (or ✗ Not found)
║ yt-dlp:   ✓ v2026.03.17       ║ (or ✗ Not installed)
║ ffmpeg:   ✓ C:\...\ffmpeg.exe ║ (or ✗ Not found)
╚════════════════════════════════╝
```

**Anti-scraping note**: If yt-dlp returns `HTTP Error 412: Precondition Failed`, add these flags to bypass Bilibili's anti-scraping:
- `--extractor-args "BiliBili:query=1"` — crucial for bypassing 412
- `--user-agent "Mozilla/5.0 ..."` — realistic browser UA
- `--add-header "Referer:https://www.bilibili.com/"` — proper referer

Without `--extractor-args "BiliBili:query=1"`, even valid cookies will fail with 412 on the latest yt-dlp.

**If any dependency is missing**, do NOT proceed with download. Instead, tell the user what's missing and how to install it:

| Missing | Installation command |
|---|---|
| yt-dlp | `pip install yt-dlp` or `python -m pip install yt-dlp` |
| ffmpeg | `winget install "FFmpeg (Essentials Build)"` or download from https://ffmpeg.org/ |
| Python | Download from https://www.python.org/downloads/ |

Wait for the user to confirm they've installed the missing component before proceeding.

### Step 2: Parse Cookies (if provided)

If the user provides a cookie string (semicolon-separated key=value pairs), convert it to Netscape format required by yt-dlp:

```python
cookie_str = "SESSDATA=abc123; DedeUserID=12345; bili_jct=xxx"

lines = ["# Netscape HTTP Cookie File"]
# Required domains for Bilibili
domains = [".bilibili.com", ".bangumi.bilibili.com", ".api.bilibili.com"]
for item in cookie_str.split(";"):
    item = item.strip()
    if "=" in item:
        k, v = item.split("=", 1)
        k, v = k.strip(), v.strip()
        if v and v != "undefined" and v != "0":
            for domain in domains:
                lines.append(f"{domain}\tTRUE\t/\tTRUE\t1735689600\t{k}\t{v}")
```

Write to a temp file (e.g. `bilibili_cookies.txt` in the output directory or system temp).

**Important**: Validate the cookies by asking the user if they're still valid (B站 cookies expire). If download later fails with quality issues, suggest refreshing cookies.

### Step 3: Check Available Formats

Use yt-dlp to list available formats and determine the best quality:

```python
import subprocess, json

cmd = [python_path, "-m", "yt_dlp", "--no-check-certificate",
       "-J",  # Print info as JSON
       url]

if cookie_file:
    cmd.extend(["--cookies", cookie_file])

result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

if result.returncode != 0:
    print(f"❌ 格式探测失败: {result.stderr}")
    return

info = json.loads(result.stdout)
title = info.get("title", "unknown")
duration = info.get("duration", 0)

# Find best video and audio formats
formats = info.get("formats", [])
best_video = None
best_audio = None

for f in formats:
    if f.get("vcodec") != "none" and f.get("acodec") == "none":
        # Video-only stream
        if best_video is None or f.get("height", 0) > best_video.get("height", 0):
            best_video = f
    elif f.get("acodec") != "none" and f.get("vcodec") == "none":
        # Audio-only stream
        if best_audio is None or f.get("abr", 0) > best_audio.get("abr", 0):
            best_audio = f

print(f"📹 视频: {title}")
print(f"⏱ 时长: {duration//60}分{duration%60}秒")
if best_video:
    print(f"🎬 最佳画质: {best_video.get('height', '?')}p ({best_video.get('format_note', '?')})")
if best_audio:
    print(f"🔊 最佳音质: {best_audio.get('abr', '?')}k")
```

Report the best available quality to the user and confirm before downloading.

**Quality reference** (based on cookie auth level):

| Cookie level | Available qualities |
|---|---|
| No cookies | 360p, 480p |
| Logged in (non-premium) | up to 1080p |
| Premium member | up to 4K + 1080p high bitrate |

### Step 4: Download and Merge

```python
import subprocess, os

# Determine format IDs
# Prefer HEVC (better quality/size ratio) over H.264
# Format ID convention: use the best video + best audio
format_spec = f"{best_video['format_id']}+{best_audio['format_id']}"

# Ensure output directory exists
output_dir = user_provided_output or os.path.expandvars(r"%USERPROFILE%\Desktop")
os.makedirs(output_dir, exist_ok=True)
output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

cmd = [python_path, "-m", "yt_dlp",
       "--no-check-certificate",
       "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
       "--add-header", "Referer:https://www.bilibili.com/",
       "--add-header", "Origin:https://www.bilibili.com",
       "--extractor-args", "BiliBili:query=1",  # Bypass 412 anti-scraping
       "-f", "bv*+ba*",  # Best video + best audio (generic format)
       "--merge-output-format", "mp4",
       "--ffmpeg-location", ffmpeg_path,
       "-o", output_template,
       url]

if cookie_file:
    cmd.extend(["--cookies", cookie_file])

print(f"📥 开始下载: {title}")
print(f"📁 保存到: {output_dir}")
print(f"⏳ 正在下载，请稍候...")

result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
```

### Step 5: Report Result

On success:
```
╔══ 下载完成 ═══════════════════════╗
║ {title}.mp4                        ║
║ 📁 {output_dir}                    ║
║ ✓ 文件大小: {size_mb}MB            ║
╚════════════════════════════════════╝
```

On failure, show the error and suggest:
1. Check if the URL is valid and accessible
2. Refresh cookies (B站 cookies expire quickly)
3. Try again with lower quality: ask user if they want to try 720p instead

## Important Notes

1. **URL validation**: Verify the URL starts with `https://www.bilibili.com/` before proceeding.
2. **Cookie expiration**: Bilibili cookies expire frequently. If download fails with 401/403 errors, tell the user to refresh cookies from browser.
3. **Large files**: Downloads over 500MB need patience. Keep timeout at 600s.
4. **Filename issues**: B站 titles may contain special characters. yt-dlp handles sanitization automatically.
5. **No concurrent downloads**: Download one file at a time unless the user explicitly asks for multiple.
6. **Output directory**: Always use Windows absolute paths. Resolve `~/Desktop` to `C:\Users\<user>\Desktop` explicitly.
