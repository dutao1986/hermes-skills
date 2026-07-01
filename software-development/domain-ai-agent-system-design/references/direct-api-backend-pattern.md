# Direct API Backend Pattern (No MCP)

A lighter-weight alternative to the full MCP-based architecture for domain AI systems. Suitable when:
- The user's data is already in a queryable database (Doris/MySQL/StarRocks)
- You need a fast prototype for demo/presentation
- There are only 3-6 API endpoints needed
- You're the sole developer and don't need skill-level isolation

## Architecture

```
Frontend (HTML/JS)
    │  HTTP (fetch / axios)
FastAPI Backend (single process)
    │
    ├── REST endpoints (GET/POST)
    ├── DB queries (pymysql)
    └── LLM calls (urllib / requests)
```

### Layer Details

| Layer | Technology | Responsibility |
|-------|-----------|---------------|
| Frontend | HTML + vanilla JS | User input, API calls, result display |
| Backend | FastAPI + uvicorn | Route handling, DB queries, LLM orchestration |
| Database | Doris (MySQL protocol) | Dimension tables, fact data |
| LLM | DashScope / DeepSeek API | Report generation, reasoning |

## Project Structure

```
project/
├── backend/
│   ├── main.py            ← FastAPI app + all routes
│   ├── db.py              ← Database connection module
│   ├── config.py              ← API keys, DB creds, model settings
│   └── requirements.txt
├── prototype.html              ← Frontend (single page)
└── *.sql                       ← Database table definitions
```

## Key Design Decisions

### Single main.py (not split across files)

For APIs with <10 endpoints, a single `main.py` is simpler than splitting into routers. Split when endpoints exceed 15-20.

### Database Module Pattern

```python
import pymysql
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

def get_conn():
    return pymysql.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER,
        password=DB_PASSWORD, database=DB_NAME,
        connect_timeout=5, charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor  # ← returns dicts
    )

def query(sql, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()
    finally:
        conn.close()
```

**Always use `DictCursor`** — row-as-dict is clearer than positional tuple access.

### LLM Call Pattern

```python
import json
from urllib.request import Request, urlopen

def call_llm(messages, model="qwen-turbo", max_tokens=2048):
    body = json.dumps({
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.3
    }).encode()

    req = Request(f"{BASE_URL}/chat/completions", body, {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    })
    resp = urlopen(req, timeout=60)
    data = json.loads(resp.read())
    content = data["choices"][0]["message"]["content"]
    return content
```

**Key points:**
- `urlopen` (stdlib) not `requests` — avoids extra dependency
- 60s timeout for LLM calls (some models take 40-50s with full prompts)
- Retry loop (3 attempts) with exponential backoff for transient errors
- For reasoning models (deepseek-reasoner, glm-5): content is often in `reasoning_content`, not `content`. Always fall back: `m.get("content","") or m.get("reasoning_content","")`

### LLM Output Parsing Pattern

When the model is instructed to output structured sections with `【】` markers:

```python
def parse_report(text: str):
    sections = {"summary": "", "diet": "", "exercise": "",
                "sleep": "", "medication": "", "risk": ""}
    parts = re.split(r'【([^】]+)】', text)
    for i in range(1, len(parts)-1, 2):
        key, val = parts[i].strip(), parts[i+1].strip()
        mapping = {"综合评估":"summary", "饮食建议":"diet", "运动建议":"exercise",
                   "睡眠改善方案":"sleep", "用药注意事项":"medication", "风险提示":"risk"}
        if key in mapping:
            sections[mapping[key]] = val
    return sections
```

### API Accountability Logging

Every endpoint must log its data source (DB vs LLM vs fixed config). See the "API Accountability Logging" section in the parent SKILL.md for the full pattern. Key implementation points:

- FastAPI middleware logs every request (method, path, params, elapsed)
- Each database query logs: SQL, params, row count
- Each model call logs: full prompt, response summary, elapsed
- Each generation step logs: input → output, with `source` tag
- DECISION-level logs answer "where did this data come from?"

## Path to Production MCP

When the API grows beyond 5-6 endpoints or you need skill-level isolation:

```
FastAPI main.py
    │  (extract into)
    ├── routers/ elders.py
    ├── routers/ diseases.py
    ├── routers/ reports.py
    ├── services/ llm.py
    └── services/ db.py

Then wrap as MCP tools:
    MCP Server A: Database lookup tools
    MCP Server B: LLM generation tool
```

But for a demo, the single-file FastAPI pattern is faster to build and debug.

## Windows Startup Sequence

```bash
# 1. Kill old process on port
powershell -Command "Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess -Force"

# 2. Start backend
python main.py
# or background:
start /B python main.py

# 3. Verify
curl http://localhost:8000/api/elders
```

## Pitfalls

1. **port conflict on restart** — Uvicorn holds the port after Ctrl+C. Always kill by PID: `powershell -Command "Stop-Process -Id <PID> -Force"`
2. **model response time** — Benchmark with actual prompt, not a "hi" test. Full assessment prompts can take 5-50x longer than simple ones.
3. **CORS from file://** — Opening HTML from local file system sends `Origin: null`. FastAPI `CORSMiddleware(allow_origins=["*"])` handles this.
4. **Chinese encoding** — `charset="utf8mb4"` in DB connection, explicit `encoding="utf-8"` in file writes.
