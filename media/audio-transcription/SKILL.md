---
name: audio-transcription
description: "Transcribe audio files (MP3, WAV, etc.) to text and save as Obsidian markdown notes. Covers local (faster-whisper) and cloud (Google Web Speech API) backends with Windows-specific fallbacks."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [audio, transcription, speech-to-text, whisper, obsidian, windows]
    related_skills: [ocr-and-documents, obsidian]
---

# Audio Transcription

Transcribe audio recordings (WeChat voice messages, meeting recordings, interview audio) to text and save as structured markdown notes in Obsidian.

## When to use

- User provides an audio file (MP3, WAV, M4A, etc.) and wants the content extracted
- WeChat voice recordings that need text extraction
- Meeting or interview recordings to be catalogued in Obsidian

## Prerequisites

- **ffmpeg** — must be installed and on PATH (audio format conversion)
- **Python 3.10+**
- **Internet** — required for cloud-based backends (Google Web Speech API)
- **Obsidian vault** — typically at `D:\software\obsidian\` on this user's setup

## Backend Comparison

| Backend | Setup | Cost | Accuracy | Windows Stability |
|---------|-------|------|----------|-------------------|
| **Google Web Speech** (recommended) | `pip install SpeechRecognition pydub` | Free | Good (Chinese) | ✅ Stable |
| **faster-whisper** (local) | `pip install faster-whisper` | Free | Better | ⚠️ segfault on git-bash (ctranslate2) |
| **openai-whisper** (local) | `pip install openai-whisper torch` + ~2GB models | Free | Best | ✅ Stable but large |

## Steps

### 1. Check file

```bash
ls -lh "<audio_path>"
file "<audio_path>"
```

### 2. Choose and install backend

**Google Web Speech (default, fastest setup):**
```bash
pip install SpeechRecognition pydub
```

**faster-whisper (better accuracy, local):**
```bash
pip install faster-whisper
```
> **Windows pitfall:** `faster-whisper` uses `ctranslate2` which can segfault on git-bash/MSYS2 even with `float32` compute type. Symptoms: "Segmentation fault" during model loading or transcription. Fall back to Google Web Speech or openai-whisper.

### 3. Transcribe

Write a Python script to a temp file (not inline `-c` — git-bash may have signal handling issues):

```python
import speech_recognition as sr
import subprocess
import os
import tempfile

audio_path = r'D:\path\to\file.mp3'

with tempfile.TemporaryDirectory() as tmpdir:
    wav_path = os.path.join(tmpdir, 'audio.wav')
    print('转换 MP3 → WAV...', flush=True)
    subprocess.run([
        'ffmpeg', '-i', audio_path, 
        '-ar', '16000', '-ac', '1', '-sample_fmt', 's16',
        '-y', wav_path
    ], check=True, capture_output=True)
    
    print('开始识别...', flush=True)
    recognizer = sr.Recognizer()
    with sr.AudioFile(wav_path) as source:
        audio = recognizer.record(source)
    
    text = recognizer.recognize_google(audio, language='zh-CN')
    print(text, flush=True)
```

### 4. Write to Obsidian vault

```python
import datetime

vault_path = r'D:\software\obsidian\微信库'
date_str = datetime.date.today().strftime('%Y%m%d')
filename = f'微信录音-{title}-{date_str}.md'

content = f"""---
title: 微信录音 - {title}
date: {datetime.date.today().isoformat()}
source: {source_name}
转写方式: Google Web Speech API
---

# {title}

{formatted_text}
"""

with open(os.path.join(vault_path, filename), 'w', encoding='utf-8') as f:
    f.write(content)
```

### 5. Organize output

- **Single recording** → flat markdown with metadata header
- **Multi-speaker or long recording** → segment with timestamps (`[{start}s -> {end}s]`)
- **Technical/domain-specific content** → extract structured summary (tables, lists) alongside raw transcript

## Known Issues & Pitfalls

- **faster-whisper segfault on git-bash:** The `ctranslate2` library crashes on Windows when run from git-bash/MSYS2 terminal. Symptoms: prints model loading message, then "Segmentation fault" (exit code 139). This happens consistently regardless of compute type (`int8`, `float32`). Workaround: use Google Web Speech API or openai-whisper.
- **Google API file size limit:** Very long audio may timeout or return incomplete results. Split into chunks if needed.
- **Google API accuracy** is good for standard Mandarin but may mangle domain-specific terms (company names, product names, technical jargon). Always flag this in the note.
- **Always write script to .py file first** — `python -c "..."` in git-bash may cause segfaults that don't occur with `python script.py`.
