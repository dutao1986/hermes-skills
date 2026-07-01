---
name: hermes-desktop
description: Install, configure, and use the Hermes Desktop companion app (fathah/hermes-desktop) — a native Electron GUI for Hermes Agent.
version: 1.0.0
author: Agent
tags: [hermes, desktop, gui, configuration, locale]
---

# Hermes Desktop

Desktop Companion for [Hermes Agent](https://github.com/NousResearch/hermes-agent) by [fathah/hermes-desktop](https://github.com/fathah/hermes-desktop). Provides a native GUI for installing, configuring, and chatting with Hermes Agent — including chat, sessions, profiles, memory, skills, tools, scheduling, messaging gateways, and more.

## Installation

### Windows

Download the latest `hermes-desktop-<version>-setup.exe` from the [Releases page](https://github.com/fathah/hermes-desktop/releases).

**Important:**
1. The installer is **not code-signed** — Windows SmartScreen will warn. Click **"More info" → "Run anyway"**.
2. Install path: `C:\Users\<user>\AppData\Local\Programs\hermes-desktop\`
3. App data: `C:\Users\<user>\AppData\Roaming\hermes-desktop\`

### Fedora (RPM)

```bash
sudo dnf install ./hermes-desktop-<version>.rpm --nogpgcheck
```

The `.rpm` is not GPG-signed. Auto-update is not supported for `.rpm` builds.

### WSL Users

If the installer stalls at `Switching to root user to install dependencies...`, Playwright is waiting for a sudo password with no TTY:

```bash
echo "$USER ALL=(ALL) NOPASSWD: ALL" | sudo tee /etc/sudoers.d/hermes-install
# …re-run the installer; once it finishes:
sudo rm /etc/sudoers.d/hermes-install
```

Tracked in [fathah/hermes-desktop#109](https://github.com/fathah/hermes-desktop/issues/109).

## Configuration

### Language / Locale

The app stores config at `~/.hermes/desktop.json` (resolves to `C:\Users\<user>\AppData\Local\hermes\desktop.json` on Windows).

To switch to Chinese:

```json
{"locale": "zh-CN"}
```

Supported locales include `en`, `zh-CN`, `zh-TW`, `ja`, `ko`, and many others (Electron Chromium locales).

Restart the app after changing.

### Backend

The app supports:
- **Local backend** — runs Hermes on `127.0.0.1:8642` (default)
- **Remote backend** — connect to a remote Hermes API server with URL + API key

## Key Paths

| What | Path |
|------|------|
| App install | `%LOCALAPPDATA%\Programs\hermes-desktop\` |
| App data | `%APPDATA%\hermes-desktop\` |
| Config | `~/.hermes/desktop.json` |
| Locale files | `%LOCALAPPDATA%\Programs\hermes-desktop\locales\` (includes `zh-CN.pak`) |

## Features (GUI-managed)

- Hermes Agent install/update wizard
- Provider setup (OpenRouter, Anthropic, OpenAI, Google, xAI, Nous Portal, local, etc.)
- Streaming chat with SSE, markdown, syntax highlighting
- Session management with FTS5 full-text search
- Profile switching
- 14 toolsets configuration
- Memory system management
- Persona (SOUL.md) editor
- Cron job builder (15 delivery targets)
- 16 messaging gateways (Telegram, Discord, DingTalk, Feishu, etc.)
- Token usage tracking

## Pitfalls

- **SmartScreen warning** on first run — always expected, not a virus
- **Locale change requires restart** — no hot-reload
- **Config file** (`desktop.json`) is in Hermes home (`~/.hermes/`), not in the app's own data directory
- **WSL users** may need passwordless sudo for Playwright dependency install
