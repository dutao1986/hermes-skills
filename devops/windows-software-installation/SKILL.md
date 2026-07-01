---
name: windows-software-installation
description: Install Windows software from a Hermes agent running on Git Bash (MSYS2/MINGW64) — winget, MSI, EXE installers, path resolution, and verification.
trigger:
  - User asks to install a Windows application
  - User asks to check/set up a Windows tool
  - Environment setup tasks on Windows (Git Bash)
tags: [windows, installation, winget, msiexec, software, setup, devops]
supporting_files:
  references/mouse-without-borders.md: Concrete reference for installing Microsoft Garage Mouse Without Borders v2.2.1 — download URL, winget ID, file layout, post-install setup.
---

# Windows Software Installation (Git Bash / Hermes Agent)

## Environment Context

Hermes on this host runs inside **Git Bash (MSYS2/MINGW64)** — NOT PowerShell or cmd.exe. This matters because:

- `/tmp/` maps to `C:\Users\<user>\AppData\Local\Temp\` — use `pwd -W` to resolve the Windows path.
- POSIX shell syntax works; PowerShell builtins (`Get-ChildItem`, `$env:FOO`) do NOT.
- MSYS-style paths (`/c/Users/...`) work alongside native Windows paths (`C:\Users\...`).

## Installation Methods (in preference order)

### Method 1: winget (Windows Package Manager) — PREFERRED

winget handles admin elevation automatically and is the most reliable method.

```bash
# Install
winget install --id <PackageId> --silent --accept-package-agreements

# Check if already installed
winget list --id <PackageId>

# Search for a package
winget search <name>
```

**Finding Package IDs**: Use `winget search <name>` to find the exact ID (e.g., `Microsoft.MouseWithoutBorders`).

### Method 2: MSI Installer (direct download + msiexec)

When winget is unavailable or the package isn't on winget:

```bash
# 1. Download the MSI
curl -L "<download_url>" -o "/tmp/setup.msi" -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64)..."

# 2. Find the real Windows path of /tmp/
WINDOWS_TEMP=$(cd /tmp && pwd -W)

# 3. Install via cmd.exe (handles Windows paths correctly)
cmd.exe /c "msiexec /i \"$WINDOWS_TEMP\\setup.msi\" /quiet /norestart"
```

**Finding download URLs from Microsoft Download Center:**

```bash
# From confirmation page — often reveals direct .msi/.exe links
curl -sL "https://www.microsoft.com/en-us/download/confirmation.aspx?id=<ID>" \
  -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ..." | grep -oP 'https://[^"]*\.msi'

# Or from the details page
curl -sL "https://www.microsoft.com/en-us/download/details.aspx?id=<ID>" \
  -A "..." | grep -oP 'https://[^"]*\.msi'
```

### Method 3: EXE Installer (direct download + silent switches)

```bash
# Download
curl -L "<download_url>" -o "/tmp/setup.exe" -A "..."

# Find silent install switch — common ones: /S, /silent, /quiet, /verysilent
# Try first without flags to see the installer type
cmd.exe /c "$(pwd -W)\\setup.exe /S"
```

## Verification Methods

After installation, verify using multiple methods:

```bash
# 1. winget list (most reliable)
winget list --id <PackageId>

# 2. Start menu shortcut
find "/c/ProgramData/Microsoft/Windows/Start Menu" -iname "*<name>*" 2>/dev/null

# 3. Installation directory
find "/c/Program Files" -iname "*<name>*" -maxdepth 2 2>/dev/null
find "/c/Program Files (x86)" -iname "*<name>*" -maxdepth 2 2>/dev/null

# 4. Registry (slow, may timeout)
powershell.exe -Command "Get-ItemProperty 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*' | Where-Object { \$_.DisplayName -match '<name>' } | Select-Object DisplayName, DisplayVersion, InstallDate" 2>/dev/null

# 5. Check for running process
tasklist.exe 2>/dev/null | grep -iE "<name>"
```

## Pitfalls

- **msiexec exit code 67** = `ERROR_INSTALL_PACKAGE_REJECTED` — usually means **admin rights required**. The cmd.exe approach may work but PowerShell `Start-Process -Verb RunAs` needs an interactive UAC prompt and **will fail silently in non-interactive sessions**. Use winget instead when possible.
- **PowerShell RunAs** does not work in headless/non-interactive sessions — UAC can't be auto-approved.
- **cmd.exe only shows its banner** when msiexec runs — the actual install happens in the background. Wait a few seconds, then verify.
- **Path confusion**: Git Bash paths (`/c/Users/...`) work in most Windows commands, but msiexec prefers native Windows paths. Use `pwd -W` to get the Windows equivalent.
- **`/tmp/` in Git Bash** is NOT the same as Windows `%TEMP%` location — it's at `C:\Users\<user>\AppData\Local\Temp\`. Confirm with `pwd -W`.
- **winget may show progress bars** for available source updates on first run — this is normal, not an error.
- **Some MSI installers** require a reboot (`/norestart` flag is respected by most but not all installers).
- **Proxy/VPN conflicts with LAN tools**: If the installed software relies on LAN broadcast or direct TCP/UDP (e.g., Mouse Without Borders, file sharing, printer discovery), a proxy/VPN client (v2rayN, Clash, Shadowsocks TUN mode) will isolate the machine on a virtual network adapter. **Fix**: enable "Bypass LAN" / "绕过局域网" / "直连局域网" in the proxy client settings. This is a post-install tuning step, not an installation failure.
- **MWB settings are GUI-only**: Mouse Without Borders stores its configuration only via the tray icon → Settings dialog. No registry keys, no config files. To change encryption, clipboard sharing, or logging, the user must interact with the GUI manually — the agent can only provide instructions, not automate it.
