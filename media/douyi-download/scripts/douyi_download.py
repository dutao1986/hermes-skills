#!/usr/bin/env python3
"""
douyi_download.py — 抖音视频下载脚本
用法: python douyi_download.py <video_id> [output_path]

依赖: Python 3.10+, Camofox 浏览器运行中 (localhost:9377)
Cookie 存储在: D:\software\obsidian\爬虫\抖音-常见组件.md
"""
import json, urllib.request, urllib.error, re, sys, os, time

CAMOFOX = "http://localhost:9377"
COOKIE_NOTE = r'D:\software\obsidian\爬虫\抖音-常见组件.md'
DEFAULT_OUTPUT = r'C:\Users\86158\Desktop'

def api(method, path, data=None, timeout=30):
    url = f"{CAMOFOX}{path}"
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return {"error": str(e), "body": e.read().decode()[:500]}
    except Exception as e:
        return {"error": str(e)}

def read_cookies():
    """从 Obsidian 笔记读取 cookie 字符串"""
    with open(COOKIE_NOTE, 'r', encoding='utf-8') as f:
        content = f.read()
    match = re.search(r'cookie:\s*\n(.+)', content)
    if not match:
        raise Exception(f"未在 {COOKIE_NOTE} 中找到 cookie")
    return match.group(1).strip()

def parse_cookies(cookie_str):
    """解析 cookie 字符串为 Camofox 格式列表"""
    pairs = cookie_str.split(';')
    cookie_list = []
    for pair in pairs:
        pair = pair.strip()
        if not pair or '=' not in pair or pair == 'douyin.com':
            continue
        name, value = pair.split('=', 1)
        cookie_list.append({"name": name.strip(), "value": value.strip(),
                            "domain": ".douyin.com", "path": "/"})
    return cookie_list

def download_video(url, output_path, headers):
    """带 headers 下载 MP4 文件"""
    req = urllib.request.Request(url, headers=headers)
    resp = urllib.request.urlopen(req, timeout=300)
    
    chunk = resp.read(16)
    if b'ftyp' not in chunk:
        raise Exception(f"非 MP4 响应: {chunk.hex()}")
    
    total = len(chunk)
    with open(output_path, 'wb') as f:
        f.write(chunk)
        while True:
            c = resp.read(65536)
            if not c:
                break
            f.write(c)
            total += len(c)
    return total

def main():
    if len(sys.argv) < 2:
        print("用法: python douyi_download.py <video_id> [输出路径]")
        print("示例: python douyi_download.py 7653790596447866147")
        sys.exit(1)
    
    video_id = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else \
        os.path.join(DEFAULT_OUTPUT, f'douyin_{video_id}.mp4')
    
    print(f"1. 读取 cookie...")
    cookie_str = read_cookies()
    cookie_list = parse_cookies(cookie_str)
    print(f"   解析到 {len(cookie_list)} 个 cookie")
    
    # 检查 Camofox 是否运行
    health = api("GET", "/health")
    if 'error' in health:
        print("❌ Camofox 未运行，请先启动: cd /d/software/camofox-browser && npm start")
        sys.exit(1)
    print(f"✅ Camofox 运行中")
    
    # 随机 userId 避免 session 冲突
    user_id = f"douyin_{int(time.time())}"
    
    print(f"\n2. 创建 Tab + 导航到视频页...")
    tab = api("POST", "/tabs", {
        "userId": user_id, "sessionKey": "dl",
        "url": f"https://www.douyin.com/video/{video_id}"
    })
    tab_id = tab.get("tabId")
    if not tab_id:
        print(f"❌ 创建 Tab 失败: {tab}")
        sys.exit(1)
    print(f"   Tab ID: {tab_id}")
    
    print(f"\n3. 注入 Cookie...")
    time.sleep(3)
    r = api("POST", f"/sessions/{user_id}/cookies", {"cookies": cookie_list})
    print(f"   注入 {r.get('count', 0)} 个 cookie")
    
    print(f"\n4. 等待页面加载 (20s)...")
    time.sleep(20)
    
    print(f"\n5. 提取 API URL...")
    r = api("POST", f"/tabs/{tab_id}/evaluate", {
        "userId": user_id,
        "expression": """
JSON.stringify(performance.getEntriesByType('resource')
    .filter(e => e.name.includes('aweme/detail'))
    .map(e => ({url: e.name, size: e.transferSize})))
"""
    })
    entries = json.loads(r.get('result', '[]'))
    if not entries:
        print("❌ 未找到 aweme/detail API 调用")
        sys.exit(1)
    
    api_url = entries[0]['url']
    print(f"   API URL ({len(api_url)} chars) ✅")
    
    print(f"\n6. 复刻 API 请求获取 CDN 地址...")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:135.0) Gecko/20100101 Firefox/135.0',
        'Referer': 'https://www.douyin.com/',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Origin': 'https://www.douyin.com',
        'Cookie': cookie_str,
    }
    
    req = urllib.request.Request(api_url, headers=headers)
    resp = urllib.request.urlopen(req, timeout=15)
    data = json.loads(resp.read())
    
    detail = data.get('aweme_detail', data)
    bit_rates = detail.get('video', {}).get('bit_rate', [])
    if not bit_rates:
        print("❌ 响应中未找到 bit_rate")
        sys.exit(1)
    
    # 选择最高画质
    best = bit_rates[0]
    url_list = best.get('play_addr', {}).get('url_list', [])
    if not url_list:
        print("❌ play_addr 中未找到 url_list")
        sys.exit(1)
    
    cdn_url = url_list[0]
    file_size = best.get('play_addr', {}).get('data_size', 0)
    bit_rate = best.get('play_addr', {}).get('url_key', 'unknown')
    print(f"   画质: {bit_rate}")
    print(f"   大小: {file_size / 1024 / 1024:.1f} MB")
    
    print(f"\n7. 下载中...")
    download_headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:135.0) Gecko/20100101 Firefox/135.0',
        'Referer': 'https://www.douyin.com/',
        'Cookie': cookie_str,
    }
    
    total = download_video(cdn_url, output_path, download_headers)
    print(f"\n✅ 下载完成!")
    print(f"   文件: {output_path}")
    print(f"   大小: {total / 1024 / 1024:.1f} MB")
    
    # 清理 Camofox tab
    api("DELETE", f"/tabs/{tab_id}?userId={user_id}")

if __name__ == '__main__':
    main()
