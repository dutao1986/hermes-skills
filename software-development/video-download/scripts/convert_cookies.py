"""
Convert Obsidian note cookies (semicolon-separated) to Camofox injection format.
Usage: python convert_cookies.py "cookie_string" or reads from stdin
"""
import json, sys, re

def parse_cookies(cookie_str, domain=".douyin.com"):
    pairs = cookie_str.split(';')
    cookie_list = []
    for pair in pairs:
        pair = pair.strip()
        if not pair or '=' not in pair:
            continue
        name, value = pair.split('=', 1)
        cookie_list.append({"name": name.strip(), "value": value.strip(), "domain": domain, "path": "/"})
    return cookie_list

def to_netscape(cookie_list, expiry=1893456000):
    lines = ["# Netscape HTTP Cookie File"]
    for c in cookie_list:
        lines.append(f"{c['domain']}\tTRUE\t{c.get('path','/')}\tFALSE\t{expiry}\t{c['name']}\t{c['value']}")
    return '\n'.join(lines)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        cookie_str = sys.argv[1]
    else:
        cookie_str = sys.stdin.read().strip()
    
    cookies = parse_cookies(cookie_str)
    print(f"Parsed {len(cookies)} cookies")
    
    # For yt-dlp (Netscape format)
    with open('cookies_netscape.txt', 'w', encoding='utf-8') as f:
        f.write(to_netscape(cookies))
    print("Written to: cookies_netscape.txt")
    
    # For Camofox (JSON format)
    with open('cookies_camofox.json', 'w', encoding='utf-8') as f:
        json.dump({"cookies": cookies}, f, ensure_ascii=False, indent=2)
    print("Written to: cookies_camofox.json")
