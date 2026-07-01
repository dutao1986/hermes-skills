---
name: douyi-download
description: "Download Douyin (抖音) videos by using Camofox browser to get the signed API URL, then extract CDN video URL and download."
version: 1.0.0
author: user
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [douyin, video-download, camofox, tiktok-china]
---

# Douyi Download (抖音视频下载)

下载抖音视频到本地。通过 Camofox 浏览器获取带签名的 API 请求 URL，从中提取 CDN 视频地址，直接下载 MP4。

## 原理

yt-dlp 等工具无法下载抖音视频，因为抖音 Web API 需要 `a_bogus`、`verifyFp`、`x-secsdk-web-signature` 等浏览器端生成的签名参数（见 yt-dlp 源码注释: `TODO: Run verification challenge code to generate signature cookies`）。

本方案通过 Camofox 浏览器实际渲染页面，从 Performance API 拿到带签名的完整 API URL，再复刻请求拿到 CDN 视频地址。

## 前置条件

- **Camofox 浏览器**：`D:\software\camofox-browser`（或配置路径）
- **Cookie**：存在 Obsidian 笔记 `D:\software\obsidian\爬虫\抖音-常见组件.md` 中
- **ffmpeg**：已安装（用于合并，可选）
- **Python 3.10+**

## 工作流程

```
1. 启动 Camofox（若未运行）
2. 创建 Tab → 导航到视频页
3. 注入 Cookie → 等待页面加载
4. 从 Performance API 提取 aweme/detail/ 完整请求 URL
5. Python 复刻请求（Cookie + 全部参数）
6. 从响应中提取 play_addr.url_list[0]（CDN 地址）
7. 带 Referer/UA 下载 MP4
```

## 使用方式

```python
python scripts/douyi_download.py <video_id>
```

示例：
```bash
# 视频 ID 从 URL 中获取：https://www.douyin.com/video/7653790596447866147
python scripts/douyi_download.py 7653790596447866147
```

## 详细步骤（手动版）

### 1. 启动 Camofox

```bash
cd /d/software/camofox-browser && npm start
```

### 2. 创建 Tab + 注入 Cookie

```bash
curl -s -X POST http://localhost:9377/tabs \
  -H "Content-Type: application/json" \
  -d '{"userId":"douyin","sessionKey":"dl","url":"https://www.douyin.com/"}' 
```

```bash
# 从 Obsidian 笔记读取 cookie，解析为 JSON，POST 注入
```

### 3. 导航到视频页

```bash
curl -s -X POST "http://localhost:9377/tabs/{tab_id}/navigate" \
  -H "Content-Type: application/json" \
  -d '{"userId":"douyin","url":"https://www.douyin.com/video/{video_id}"}'
```

等待 15-20 秒让页面加载完成。

### 4. 提取 API URL

从浏览器的 Performance API 获取带签名的完整 API URL：

```javascript
JSON.stringify(performance.getEntriesByType('resource')
    .filter(e => e.name.includes('aweme/detail'))
    .map(e => ({url: e.name, size: e.transferSize, duration: e.duration})))
```

### 5. 下载

用 Python 复刻该请求（带 Cookie + 全部 query 参数），从响应中提取 `aweme_detail.video.bit_rate[0].play_addr.url_list[0]`，带 Headers 下载 MP4。

## 关键点

- **Cookie 必须有效** — 存储在 `D:\software\obsidian\爬虫\抖音-常见组件.md` 中
- **API URL 必须完整** — 包括 `a_bogus`、`verifyFp`、`x-secsdk-web-signature`、`timestamp` 等签名参数
- **下载需要 Headers** — CDN 需要 `Referer: https://www.douyin.com/` 和 `User-Agent`
- **选用最高画质** — `bit_rate[0]` 通常是最高码率，`data_size` 最大的

## 已知问题

- Cookie 会过期，需要在浏览器中重新登录后更新 Obsidian 笔记
- Camofox 需要提前启动（约 10-15 秒）
- 视频长度较长（如 27 分钟）时下载时间较长
- CDN URL 有时效性，建议尽快下载

## 参考

- Obsidian 笔记：`D:\software\obsidian\爬虫\抖音资料.md`
- Cookie 配置：`D:\software\obsidian\爬虫\抖音-常见组件.md`
