# Mouse Without Borders — Installation & Tuning Reference

**Product**: Microsoft Garage Mouse without Borders v2.2.1.327
**Purpose**: Share one mouse/keyboard across up to 4 Windows PCs on the same LAN
**Official page**: https://www.microsoft.com/en-us/download/details.aspx?id=35460

## Download URL

```
https://download.microsoft.com/download/6/5/8/658afc4c-dc02-4cb8-839d-10253e89fff7/MouseWithoutBordersSetup.msi
```

## winget Package ID

```
Microsoft.MouseWithoutBorders
```

## Installation Path

```
C:\Program Files (x86)\Microsoft Garage\Mouse without Borders\
```

## Key Files

| File | Size | Purpose |
|---|---|---|
| MouseWithoutBorders.exe | 720 KB | Main application |
| MouseWithoutBordersHelper.exe | 52 KB | Helper process |
| MouseWithoutBordersSvc.exe | 30 KB | Windows service |

## Start Menu Shortcut

```
C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Microsoft Garage\Mouse without Borders.lnk
```

## Verification

```powershell
winget list --id Microsoft.MouseWithoutBorders
tasklist.exe | findstr /i mouse
```

## Post-Install Setup

1. Launch from Start Menu → "Mouse without Borders"
2. A security code is displayed — enter it on other computers running the same software
3. All computers must be on the same local network
4. Alternative: connect via IP address directly

## Proxy/VPN Conflicts

MWB uses LAN broadcast to discover peers and TCP port 51999 for data.
**v2rayN (or any proxy/VPN with virtual network adapter)** will prevent connection because:

- The proxy's virtual NIC isolates LAN traffic
- Two computers on the same physical LAN appear on different logical networks
- MWB broadcasts can't reach the other machine

### Fix: v2rayN

1. v2rayN tray icon → right-click → **路由设置** → **基础设置**
2. Enable **"绕过局域网"** (Bypass LAN)
3. Save — MWB should connect immediately without restarting the proxy

### Fix: Other proxy/VPN tools

Look for a "Bypass LAN traffic" / "Ignore local network" / "直连局域网" setting.
If using TUN mode, ensure "不代理局域网" is checked.

## Performance Tuning (Post-Install)

MWB has no command-line configuration — all settings are in the GUI.
Right-click the **MWB tray icon** (two mice) → **Settings** → apply these:

| Setting | Change | Why |
|---|---|---|
| **Encrypt connection** | OFF | Unnecessary on LAN; encryption adds significant latency |
| **Save event log** | OFF | Reduces disk I/O overhead |
| **Clipboard sharing** | ON (ensure checked) | Clipboard sync across machines, ON by default but verify |
| **Copy/paste file** | ON (ensure checked) | Allows dragging files across machines |

After changing settings, close and reopen the Settings window to confirm they stuck.

## Connection Troubleshooting

**Symptom: Can't connect even after bypassing proxy**
- Check Windows Firewall: ensure inbound TCP on port 51999 is allowed for `MouseWithoutBorders.exe`
- Run `ping <other-machine-IP>` to verify basic LAN connectivity
- Both machines must be on the same subnet (192.168.x.x)

**Symptom: Connected but laggy/stuttery**
- Both machines on WiFi? Try at least one wired
- Turn off encryption (see above) — biggest single improvement
- Match screen resolution/scaling on both machines (especially 4K vs 1080p)
