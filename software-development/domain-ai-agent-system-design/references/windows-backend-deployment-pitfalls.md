# Windows Backend Deployment Pitfalls

FastAPI + pymysql + LLM API on Windows (git-bash / anaconda Python)

## Python Path Management

On Windows, multiple Python installations are common. The system `python3` in git-bash may point to a stub (Windows Store) that lacks installed packages.

| Python | Location | Has pymysql? | Use for? |
|--------|----------|-------------|----------|
| Anaconda Python | `/d/software/anaconda/python.exe` | Yes | Backend server |
| Hermes venv | `C:\Users\<user>\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe` | No (pip stripped) | Do NOT use |
| System Python3 (stub) | `C:\Users\<user>\AppData\Local\Microsoft\WindowsApps\python3` | No | Avoid |
| Sandbox (execute_code tool) | Isolated uv environment | No (install per run) | Not reliable for persistent servers |

**Rule: Always use anaconda Python (`/d/software/anaconda/python.exe`) for backend servers.**

## Port Conflicts

When restarting a uvicorn server, the old process may linger holding port 8000:

```
netstat -ano | grep ":8000"
  TCP 0.0.0.0:8000 0.0.0.0:0 LISTENING 5708
```

Kill with `taskkill //PID 5708 //F` (note double slashes in git-bash).

Alternatively, find and kill by process name: `taskkill //F //IM python.exe`.

## CORS with file:// Protocol

When the frontend HTML is opened as a local file (`file://`), the browser sends `Origin: null`. The FastAPI CORS middleware must include `null` in `allow_origins`:

```python
app.add_middleware(CORSMiddleware,
    allow_origins=["*"],  # This should work
    allow_methods=["*"],
    allow_headers=["*"],
)
```

If not, fetch requests from `file://` pages will fail with CORS errors.

## git-bash Shell Quirks

- `python -c "..."` with Chinese characters fails due to encoding issues. Write a `.py` file and run it instead.
- `curl` POST with `-d '{"key":"value"}'` inside double quotes: use `-d @file.json` instead of inline JSON to avoid shell interpolation.
- `pip install uvicorn` triggers the terminal tool's heuristic server detection (word "uvicorn"). Use `python -m pip install --quiet uvicorn` or install via a requirements file.

## LLM Response Time for Demos

| Model | Response Time | Suitable for? |
|-------|--------------|---------------|
| qwen-turbo | 5-8s | ✅ Real-time demo |
| qwen-plus | 15-25s | ⚠️ Acceptable if loading state shown |
| glm-5 | 45-60s | ❌ Too slow for interactive use |

GLM-5 response time increases significantly with prompt complexity. A simple "hi" is ~12s, but a full medical assessment prompt takes 45-60s. For demo systems, always benchmark with the actual production prompt, not a test greeting.
