# Agent Skills + MCP Framework Pattern

A concrete implementation pattern for building domain-specific AI agents with callable skills, MCP exposure, and intent-based routing.

## Directory Structure

```
backend/
├── main.py                    # FastAPI entry point
├── db.py                      # Database connection
├── config.py                  # Configuration
└── ai_tool/                   # Agent framework
    ├── __init__.py
    ├── registry.py            # Skill registry (base class + registration + execution)
    ├── agent.py               # Agent core (intent classification + routing + response)
    ├── skills/
    │   ├── __init__.py
    │   └── all.py             # All skill implementations
    └── mcp/
        ├── mcp_server.py      # MCP server (exposes skills as MCP tools via stdio)
        └── mcp_client.py      # MCP client (calls MCP server tools)
```

## Registry Pattern (`registry.py`)

### Base Classes

```python
@dataclass
class SkillResult:
    success: bool
    data: Any = None
    error: str = ""
    source: str = "DB"  # DB / LLM / MIXED / FIXED_CONFIG
    rows_count: int = 0

class BaseSkill:
    name: str = ""
    description: str = ""       # Shown to LLM for intent classification
    parameters: dict = {}       # JSON Schema for function calling

    def execute(self, **kwargs) -> SkillResult:
        raise NotImplementedError
```

### Registration API

```python
_skills: dict[str, BaseSkill] = {}
def register_skill(skill: BaseSkill): ...
def get_skill(name: str) -> BaseSkill | None: ...
def list_skills() -> list[dict]:     # Returns [{name, description, parameters}]
def execute_skill(name, **kwargs):   # Executes a skill by name
```

### Parameter Schema Convention

Each skill defines its parameters as a JSON Schema dict:

```python
parameters = {
    "type": "object",
    "properties": {
        "keyword": {"type": "string", "description": "搜索关键词"},
        "limit": {"type": "integer", "description": "返回数量"},
    }
}
```

## Agent Core Pattern (`agent.py`)

### Three-Stage Pipeline

```
User message + context
    │
    ▼
Stage 1: Intent Classification
    ├── Keyword matching (fast path, ~0ms)
    │   ├── (["助眠音乐", ...], "query_music")
    │   ├── (["查长者", ...], "query_elder")
    │   └── ...
    └── LLM classification (fallback, ~3s)
    │
    ▼
Stage 2: Parameter Extraction
    ├── Music: "听什么音乐" → "助眠"
    ├── Elder: "查E_1020" → {elder_id: "E_1020"}
    └── Disease: "高血压" → {keyword: "高血压"}
    │
    ▼
Stage 3: Execute + Generate
    ├── Try MCP call → fallback to direct skill call
    ├── Inject skill result data into system prompt
    └── Generate reply with LLM
```

### Multi-Turn Conversation Integration

The agent receives `history` alongside `message` and `context`. Inject history between system prompt and current user message:

```python
def chat(self, message, context=None, history=None):
    messages = [{"role": "system", "content": system}]
    for h in (history or []):
        if isinstance(h, dict) and "role" in h and "content" in h:
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": message})
    reply = call_llm(messages)
    return {"reply": reply, ...}
```

History flows: frontend JS array → FastAPI AgentRequest → agent_chat() → SleepAgent.chat(). No session storage needed.

## Integration with FastAPI

```python
class AgentRequest(BaseModel):
    message: str
    context: dict = {}
    history: list[dict] = []

@app.post("/api/agent/chat")
def agent_chat(req: AgentRequest):
    from ai_tool.agent import agent_chat as agent_run
    result = agent_run(req.message, req.context, req.history)
    return {"code": 0, "data": {"reply": result["reply"]}}
```

## Pitfalls

1. **Skill import path** — Add `sys.path.insert(0, parent_dir)` in each skill file; the agent import context doesn't inherit the FastAPI app's path.
2. **MCP import path** — Use qualified `from mcp.mcp_client import get_client`. Both `ai_tool/` and `backend/` in sys.path.
3. **Music column naming** — `music_category` / `music_subcategory` / `music_type`. Always `DESC` the table.
4. **Empty skill results** — 0 rows fall through to LLM knowledge. Log empty-result cases to debug.
5. **Keyword overlap** — Avoid single-char keywords. Use 2-3 char compounds: "听音乐", not "听".
6. **__pycache__ stale imports** — Edit `.py` in subpackage → old `.pyc` loaded. Clear before restart: `shutil.rmtree(...__pycache__)`.
7. **History not sent** — If history is empty on backend, check frontend `chatHistory.push()` and `slice(-10)` on send.
