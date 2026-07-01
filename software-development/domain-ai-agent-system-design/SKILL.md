---
name: domain-ai-agent-system-design
description: "Design domain-specific AI agent systems with Hermes Agent — architecture, MCP servers, skills, database integration, and frontend. Covers the full stack from knowledge base design to deployment."
version: 1.3.0
author: Hermes Agent
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [architecture, system-design, mcp, agent, healthcare, demo]
    related_skills: [hermes-agent, writing-plans, dingtalk]
---

# Domain-Specific AI Agent System Design

Design and build a production-grade domain AI agent system using Hermes Agent as the orchestrator, custom MCP servers for data access, Hermes Skills for domain logic, and a frontend for demo/presentation.

## Architecture Pattern

```
Frontend (Streamlit / HTML / CLI)
    │  HTTP / WebSocket
Hermes Agent (Orchestration Layer)
    │
    ├── Skill 1: Domain Assessment
    ├── Skill 2: Condition Analysis
    └── Skill 3: Recommendation
    │       │           │
    ├── MCP Server A: Knowledge Base (structured domain data)
    ├── MCP Server B: Patient/User Data (database)
    └── LLM API (DeepSeek / Qwen / OpenAI)
```

### Layer Responsibilities

| Layer | Technology | Role |
|-------|-----------|------|
| **Frontend** | Streamlit / Gradio / HTML | User input + result display |
| **Orchestrator** | Hermes Agent | Task decomposition, skill dispatch, context management |
| **Skills** | SKILL.md files | Domain-specific processing logic |
| **MCP Servers** | Python + FastMCP | Structured data access + knowledge retrieval |
| **Database** | MySQL / PostgreSQL | Persistent domain data |
| **LLM** | DeepSeek API / Ollama | Reasoning, generation, understanding |

## MCP Server Design

### Pattern A: Knowledge Base Server

A read-heavy MCP server that provides structured domain knowledge. Data lives in files (YAML/JSON) or a database.

**Typical tools:**
```
search_condition(query)       → lookup domain knowledge
get_treatment_options(cond)   → retrieve treatment references
check_interaction(drugA, B)  → check cross-references
```

**Implementation approach:**
- Data stored as YAML files (version-controlled, easy to edit)
- Loaded into memory at startup for fast lookups
- Each domain entity gets a structured schema

Example YAML structure (see `references/knowledge-base-yaml-template.md`):
```yaml
name: 2型糖尿病
sleep_impact:
  summary: "血糖波动影响自主神经，失眠发生率增加40%"
  mechanisms:
    - "夜间低血糖→觉醒反应"
    - "神经病变→不适感影响入睡"
recommendations:
  non_drug_first: true
  avoid_drugs: ["苯二氮卓类"]
```

### Pattern B: Data Service Server

A CRUD MCP server that connects to the database for user/patient data.

**Typical tools:**
```
get_patient(id)              → fetch patient record
create_patient(info)         → new patient
list_demo_cases()            → pre-built demo scenarios
save_consultation(record)    → log interaction history
```

**Implementation approach:**
- Python + FastMCP with MySQL/PostgreSQL connector
- Connection pooling for performance
- Parameterized queries (never string interpolation)

## Hermes Skill Decomposition

### Skill Granularity Rules

1. **One skill = one domain concern.** Don't put disease analysis and treatment recommendation in the same skill.
2. **Skills communicate via MCP.** Skill A writes a result file, Skill B reads it via MCP.
3. **Each skill has a SKILL.md with:**
   - Trigger conditions (when to load this skill)
   - Input/output spec
   - Step-by-step instructions
   - Error handling
   - Pitfalls

### Typical 3-Skill Decomposition

| Skill | Input | Output | Example |
|-------|-------|--------|---------|
| **Assessment** | Raw user description | Structured analysis | disease-assessment → 疾病对睡眠的影响 |
| **Analysis** | Assessment results | Classification + severity | sleep-analysis → 失眠类型+严重程度 |
| **Recommendation** | Assessment + Analysis | Treatment plan | treatment-recommendation → 方案+注意事项 |

## Phase 0: Survey Existing Data Assets

**Before designing anything new, always survey existing data.** Many projects already have valuable data you can leverage.

### Steps

1. **List all SQL/DDL files** in the project directory:
   ```bash
   ls *.sql  # find all table definitions
   ```

2. **Read each SQL file's header comments** — they contain the table's purpose, relationships, and usage patterns. Pay attention to:
   - Table name → schema hierarchy (e.g., `global_model_ec_dim` = dimension layer)
   - ENGINE type → OLAP (Doris/StarRocks) vs InnoDB (MySQL)
   - KEY definitions → UNIQUE KEY, DUPLICATE KEY, PRIMARY KEY
   - Comment headers → often document the table's role in the data pipeline

3. **Map table relationships** — Dimension tables (DIM) are lookups; fact tables (DWD/DWS/ADS) contain business events. Draw the relationship chain:
   ```
   elder_profile → diseases → risks → plans → music
   ```

4. **Check if data already exists** — Ask the user or run `SELECT COUNT(*)` on each table. Existing data means you skip the knowledge base creation step entirely.

5. **Identify what's missing** — You may only need an thin API/MCP layer + frontend, not a full knowledge base.

### Why This Matters

In production systems (especially 康养/data platforms), the data model is often already well-designed with:
- Standardized dimension tables (disease → risk → plan → music)
- ICD-10 coded diseases with sleep impact analysis
- Pre-built risk assessment rules
- Scored/prioritized intervention plans

In these cases, the AI agent's job is **query + orchestrate + LLM generate**, not **build from scratch**.

**Rule of thumb:** If the user already has 3+ populated dimension tables that form a chain (A→B→C→D), do NOT build a new knowledge base. Build a thin MCP wrapper that queries the existing tables, and let the LLM orchestrate. This cuts development time by 50-70%.

## Database Schema Design

For domain data, design tables following this pattern (see `references/domain-database-schema.md`). If existing tables already cover your domain, skip to building MCP servers that query them rather than creating new tables.

```sql
-- Core entity table
CREATE TABLE entity_profile (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    conditions TEXT,        -- JSON array of conditions
    medications TEXT,       -- JSON array of current meds
    created_at DATETIME
);

-- Domain records table
CREATE TABLE domain_record (
    id INT AUTO_INCREMENT PRIMARY KEY,
    entity_id INT,
    condition_name VARCHAR(100),
    description TEXT,
    severity ENUM('mild','moderate','severe'),
    created_at DATETIME,
    FOREIGN KEY (entity_id) REFERENCES entity_profile(id)
);

-- Output/results table
CREATE TABLE recommendation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    record_id INT,
    content TEXT,          -- JSON of treatment plan
    llm_model VARCHAR(50),
    created_at DATETIME,
    FOREIGN KEY (record_id) REFERENCES domain_record(id)
);

-- Demo cases table (pre-built scenarios)
CREATE TABLE demo_case (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200),
    description TEXT,
    input_data TEXT,       -- JSON of preset input
    sort_order INT
);
```

## AI-Native Data Warehouse Design

For systems that will serve AI agents (recommendation, RAG, personalized reasoning), the underlying data model must shift from "store for statistics" to "design for AI understanding/recall/reasoning." See `references/ai-data-modeling-guide.md` for the full guide.

**Core principle:** Replace comma-separated VARCHAR tags with **tag dimension tables + many-to-many relationship tables** (`dim_health_tag` + `rel_elder_health_tag` + `rel_plan_tag`). This enables the AI to query by `tag_id JOIN` instead of `LIKE '%condition%'`, which is required for RAG, embedding, and cross-domain recommendations.

**Staged approach:**
- Phase 1: VARCHAR tags OK (ship fast)
- Phase 2: Add `dim_tag` + `rel_xxx_tag` bridges
- Phase 3: Embedding + vector retrieval

Check the guide before designing new schemas for AI-facing projects.

## Knowledge Base Design

### Structure

```
knowledge_base/
├── conditions/           # Domain conditions/entities
│   ├── condition_a.yaml
│   └── condition_b.yaml
├── categories/           # Classification data
│   ├── type_a.yaml
│   └── type_b.yaml
├── treatments/           # Treatment/recommendation data
│   ├── approach_a.md
│   └── approach_b.md
└── references/           # Cross-reference tables
    └── interactions.yaml
```

### Design Principles

1. **One file per entity** — easy to add/edit without touching other files
2. **YAML for structured data** — machine-readable, human-editable, version-controllable
3. **Markdown for prose** — for longer explanations, background knowledge
4. **Cover the 80% case** — 5-10 entities cover most scenarios; add more as needed
5. **Each entity includes:**
   - Basic info (name, prevalence, demographics)
   - Cross-domain impacts (e.g., how this condition affects sleep)
   - Recommendations (dos and don'ts)
   - References (what to avoid, what to prefer)

## LLM Integration

### Provider Choice

| Scenario | Recommended | Why |
|----------|-------------|-----|
| **Demo with internet** | DeepSeek API | Fast, strong Chinese, no GPU needed |
| **Offline demo** | Ollama + Qwen2.5 7B | Runs on CPU, decent for demos |
| **Production** | DeepSeek / Qwen API | Reliability + speed |

### Response Time Considerations

**Always benchmark with the actual production prompt.** A model that responds in 2s to "say hi" may take 50s with a full medical assessment prompt.

| Model | Simple Prompt | Full Assessment | Verdict |
|-------|:------------:|:---------------:|:-------:|
| qwen-turbo | 1-2s | 5-8s | ✅ Best for demos |
| qwen-plus | 3-5s | 15-25s | ⚠️ Acceptable |
| glm-5 | 12s | 45-60s | ❌ Too slow for interactive |
| deepseek-chat | 2-3s | 8-15s | ✅ Good balance |

For demo systems, target <15s total response time including database queries. If the chosen model exceeds this, either switch models or add progressive loading UI (show placeholder sections as they complete).

### Mitigating Hallucination (Critical for Healthcare)

1. **RAG constraint** — LLM can only recommend what's in the knowledge base. If something isn't in the KB, it must say "not in knowledge base, consult a doctor."
2. **Template-first** — Fill structured fields from KB data, use LLM only for natural language polish
3. **Explicit disclaimer** — Every output includes "本建议仅供参考，请遵医嘱" or equivalent
4. **Input guardrails** — Reject non-domain queries politely
5. **Output validation** — Check that key fields (drug names, dosages) match known values from KB

### Prompt Template Pattern

Use a structured few-shot prompt:

```
你是一个{domain}领域的专家助手。基于以下信息回答问题。

## 知识库信息
{knowledge_base_results}

## 用户输入
{user_input}

## 输出要求
1. 请只基于知识库信息回答
2. 如果知识库信息不足，明确说明"此信息不在知识库中"
3. 按以下结构输出：
   ▎综合评估
   ▎建议方案
   ▎注意事项
4. 结尾必须包含：本建议仅供参考，请咨询专业人士
```

## Demo Frontend (Streamlit)

### Recommended Structure

```python
import streamlit as st

st.set_page_config(page_title="系统名称", layout="wide")
st.title("🏥 系统演示标题")

# Sidebar: preset demo cases
with st.sidebar:
    st.header("📋 预设案例")
    for case in demo_cases:
        if st.button(f"▶ {case['title']}"):
            st.session_state.input = case['input_data']

# Main area: input form
col1, col2 = st.columns(2)
with col1:
    condition = st.text_input("疾病名称")
with col2:
    description = st.text_area("症状描述")

if st.button("生成方案"):
    with st.spinner("AI 分析中..."):
        result = call_backend(condition, description)
        # Display result with markdown
        st.markdown("---")
        st.markdown(result)
```

### Design Principles for Demo

1. **预设案例按钮** — One-click to show the system working; reduces demo risk
2. **结果用 markdown 渲染** — Clean, formatted output
3. **加载状态** — spinner/loading indicator while LLM is working
4. **错误处理** — If LLM fails, fall back to knowledge base direct lookup
5. **移动端适配** — Use Streamlit's built-in responsive layout

### Hierarchical Data Selection UI

When domain data has a natural category→item hierarchy (e.g., disease_category → disease_name), present it as a **two-column selector** rather than a flat list or multi-select dropdown.

**Layout:**

```
┌────────────────────┬──────────────────────────────┐
│ Category List      │ Items under active category  │
│                    │                              │
│  心血管      (14)  │  ☑ 原发性高血压   I10 ✓已有   │
│  内分泌      (5)   │  ☑ 2型糖尿病      E11 ✓已有   │
│  神经系统    (12)  │  ☐ 肥胖症         E66         │
│  呼吸系统    (6)   │  ☐ 甲状腺功能亢进  E05        │
│                    │                              │
│  (scrollable)      │  (scrollable, checkboxes)     │
└────────────────────┴──────────────────────────────┘
                     已选 3 项
```

**Design decisions:**
1. Left column = categories, right column = items under active category.
2. Show item counts per category on the left.
3. Auto-check items matching a user/patient profile with an "已有" badge.
4. Display real-time count below the grid.
5. Show ICD codes or stable identifiers alongside item names.

**When to use:** 10-50+ items across 3-20 categories with a stable code system. Users have pre-existing item associations.

**When NOT to use:** <10 items (simple multi-select suffices), no categorical grouping, or free-text input.

## Questionnaire-Based Assessment Design

For domain agents that need structured user input, design multiple assessment modes rather than a single free-text input. This improves demo reliability and showcases the system's data capabilities.

For detailed risk mapping rules from assessment inputs (disease names, indicators, questionnaires), see `references/risk-rule-matching-patterns.md`.

### Assessment Mode Patterns

| Mode | Use Case | Complexity | Demo Suitability |
|------|----------|-----------|-----------------|
| **Quick description** + key indicators | Casual use, first impression | Low | ⭐⭐⭐⭐⭐ |
| **Standard questionnaire** | Formal assessment, score-driven | Medium | ⭐⭐⭐⭐ |
| **Screening tool** | Rapid risk identification | Low | ⭐⭐⭐⭐⭐ |
| **Full assessment battery** | Comprehensive evaluation | High | ⭐⭐⭐ |

### Mode A: Quick Description + Key Indicators

Provide a free-text input plus structured indicator selection below it. The indicators should mirror real clinical screening dimensions:

```
▸ 入睡时间：□ <30分钟  □ 30-60分钟  □ >60分钟
▸ 夜醒次数：□ 0次  □ 1-2次  □ 3次+
▸ 早醒：□ 无  □ 有（早1h）  □ 有（早2h+）
▸ 日间状态：□ 正常  □ 困倦  □ 不可抗拒嗜睡
▸ 打鼾/呼吸：□ 无  □ 有打鼾  □ 有呼吸暂停
```

These indicators map directly to risk rules in the domain database (e.g., STOP-Bang 3+ → OSA risk).

### Mode B: Standard Questionnaires

For healthcare/elderly care domains, these questionnaires are commonly used and have established scoring → risk mappings:

| Questionnaire | Items | Score Range | Purpose | Risk Mapping |
|--------------|-------|------------|---------|-------------|
| **ISI** (Insomnia Severity Index) | 7 | 0-28 | Insomnia severity | 0-7 nil, 8-14 mild, 15-21 moderate, 22-28 severe |
| **PSQI** (Pittsburgh Sleep Quality Index) | 19 (7 components) | 0-21 | Global sleep quality | >7 = poor sleep quality |
| **STOP-Bang** | 8 | 0-8 | OSA screening | ≥3 = high OSA risk |
| **ESS** (Epworth Sleepiness Scale) | 8 | 0-24 | Daytime sleepiness | >10 = abnormal sleepiness |

**Design decision:** Questionnaires can be presented as an alternative mode alongside quick-type classification, not a replacement. Use tabs or a radio group to let users choose. ISI is the best single-questionnaire choice for demos (7 questions, clear score, actionable).

**ISI interpretation table (show below score display):**
```
得分：18 分  →  🟠 中度失眠（临床失眠）
               达到临床失眠标准，建议专科评估及干预

0-7分   → 无临床意义的失眠  ✅
8-14分  → 轻度失眠（亚临床） 🟡
15-21分 → 中度失眠（临床失眠） 🟠
22-28分 → 重度失眠（严重失眠） 🔴
```

For detailed risk mapping rules from all assessment patterns (disease names, indicators, questionnaires, quick types, medications), see `references/risk-rule-matching-patterns.md`.

For music recommendation output from treatment plans, see `references/music-plan-output-pattern.md`.

### Implementation Pattern

```python
# Tab-switch between modes
assessment_mode = st.radio("评估方式", ["快捷描述", "ISI问卷", "PSQI问卷", "STOP-Bang"])

if assessment_mode == "快捷描述":
    text = st.text_area("描述失眠情况")
    # Key indicators
    col1, col2 = st.columns(2)
    with col1:
        sleep_latency = st.selectbox("入睡时间", ["<30分钟", "30-60分钟", ">60分钟"])
    with col2:
        night_waking = st.selectbox("夜醒次数", ["0次", "1-2次", "3次+"])

elif assessment_mode == "ISI问卷":
    # Render 7 ISI questions with slider/radio
    answers = []
    for i in range(1, 8):
        score = st.slider(f"ISI-{i}", 0, 4, 2)
        answers.append(score)
    total_score = sum(answers)
    st.info(f"ISI总分: {total_score} — {'严重' if total_score > 21 else '中度' if total_score > 14 else '轻度' if total_score > 7 else '正常'}")

elif assessment_mode == "STOP-Bang":
    # 5 quick binary questions
    score = 0
    if st.checkbox("打鼾响亮"): score += 1
    if st.checkbox("白天常感疲劳"): score += 1
    if st.checkbox("有人观察到睡眠中呼吸暂停"): score += 1
    if st.checkbox("高血压"): score += 1
    if st.checkbox("BMI > 35"): score += 1
    st.info(f"STOP-Bang: {score}/8 → {'高风险' if score >= 3 else '低风险'}")
```

### Score-to-Risk Mapping (Healthcare)

Store mappings from questionnaire scores to domain risk IDs so the MCP server can directly query relevant risks:

```python
# Example: STOP-Bang score → risk_id mapping
SCORE_TO_RISK = {
    "stop_bang": {
        "threshold": 3,
        "risk_ids": ["R006"],  # OSA risk
        "additional_risks": {
            "bmi_high": ["R028"],  # weight-related risk
            "age_over_50": ["R019"]  # age-related medication risk
        }
    },
    "isi": {
        "moderate": {"min": 15, "max": 21, "risk_ids": ["R001", "R002"]},
        "severe": {"min": 22, "max": 28, "risk_ids": ["R001", "R002", "R019"]}
    }
}
```

### One-Click Demo Generation

Add a prominent "一键生成演示" button that:
1. Picks a random preset case from `demo_case` table
2. Auto-fills all assessment questions with pre-calculated scores
3. Runs the full pipeline and displays results
4. Ensures a smooth demo even if the presenter is nervous

## Development Timeline

For a full-stack domain AI agent system (one developer):

| Phase | Tasks | Time |
|-------|-------|------|
| **Foundation** | Database schema + knowledge base YAML files | 1-2 days |
| **Backend** | MCP servers + LLM integration | 1-2 days |
| **Agent Layer** | 2-3 Hermes Skills | 1 day |
| **Frontend** | Streamlit demo interface + preset cases | 1 day |
| **Integration** | End-to-end test, polish, edge cases | 1 day |
| **Total** | | **4-7 days** |

### Minimal Viable Demo (3-4 days)

1. Day 1: DB schema + 5 knowledge base YAML files
2. Day 2: MCP knowledge base server + 1 comprehensive Skill
3. Day 3: Backend API + simple Streamlit UI
4. Day 4: 8 preset demo cases + polish

## Demo Cases Design

Design 5-10 preset cases that highlight different system capabilities:

| # | Scenario | What It Tests |
|---|----------|---------------|
| 1 | Simple case, single condition | Basic flow works |
| 2 | Comorbidities (multiple conditions) | Multi-condition reasoning |
| 3 | Complex description | NLP understanding |
| 4 | Edge case (not in knowledge base) | Graceful fallback |
| 5 | Age variance | Age-adaptive recommendations |
| 6 | Severe case | Priority escalation |
| 7 | Drug interaction concern | Cross-reference capability |
| 8 | Non-domain query | Input guardrails |

## LLM Evaluation & Benchmarking

For evaluating LLM output quality in domain-specific contexts, see `references/domain-llm-evaluation-pipeline.md`. It covers the 5-layer evaluation framework (data quality → knowledge coverage → RAG → generation quality → business value), Golden Dataset design with expected_contain/expected_not_contain, multi-model parallel evaluation pipeline, AI judge scoring with weighted 4-dimension rubrics, and process isolation patterns.

## Direct API Backend Pattern (No MCP)

For fast demos where the user's data is already in a queryable database and you need 3-6 endpoints quickly, see `references/direct-api-backend-pattern.md`. This covers the FastAPI + Doris + LLM + HTML frontend architecture used for projects like the 康养睡眠评估 system, including Windows-specific startup/pitfall handling. It's lighter-weight than the full MCP pattern — suitable for prototyping before productionizing with MCP servers.

## API Accountability Logging

**Critical for any system where data sources must be traceable.** The user explicitly requires logs that distinguish whether each piece of output came from the database, the LLM, or fixed configuration.

### Log Architecture

Write structured JSON logs to a daily file. Each log entry has a `level`, `source`, and `msg` field that enables filtering and tracing.

```python
import json, os
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / f"api_{datetime.now().strftime('%Y%m%d')}.log"

def log(level, source, msg, detail=None):
    entry = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
        "level": level,
        "source": source,
        "msg": msg,
    }
    if detail:
        entry["detail"] = detail
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
```

### Log Levels by Source

| Level | Source | What to log | Answers the question |
|-------|--------|-------------|---------------------|
| `INFO` | `API` | Each request: method, path, params, status, elapsed | Who called what endpoint? |
| `DB` | `DATABASE` | SQL executed, params, row count | What data came from the database? |
| `DECISION` | `TRACE` | Stage name, input->output summary, **source tag** (DB/LLM/FIXED_CONFIG) | Where did this result come from? |
| `MODEL` | `LLM` | Full prompt, response summary, model name, elapsed | What did the LLM receive and return? |
| `INFO` | `REPORT` | Report generation start/complete, section list | What sections were generated? |

### The Source Tag (Most Important)

Every DECISION log records a `source` field that makes the data provenance explicit:

```python
log_decision("STEP3_PLAN", disease_names, matched_count, "DB")       # from database
log_decision("STEP6_PROMPT", user_prompt, model_name, "LLM")          # from model
log_decision("INIT_CONFIG", "contraindications", items, "FIXED_CONFIG")  # from code
```

This allows tracing any output back to its origin: a manager asking "this recommendation came from the dataset or the model?" gets answered from the DECISION logs.

### FastAPI Middleware for Request Logging

```python
@app.middleware("http")
async def log_requests(request, call_next):
    start = time.time()
    body = None
    if request.method == "POST":
        try:
            body = await request.json()
        except:
            body = str(await request.body())[:500]
    response = await call_next(request)
    log("INFO", "API", f"{request.method} {request.url.path}", {
        "params": {"query_params": dict(request.query_params), "body": body},
        "result": f"status={response.status_code} time={time.time()-start:.2f}s"
    })
    return response
```

### Report Parsing Pattern

When the LLM outputs structured sections with `【】` markers, use regex splitting:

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

> **Note**: The `backend-data-provenance` skill has been consolidated into this section. For deeper reference on Doris column mapping and naming quirks, see `references/doris-column-discovery.md`. The logging architecture covered above (DECISION/DB/MODEL log levels, source tags) is the canonical pattern — backend-data-provenance provided the same pattern as a standalone skill.

**CRITICAL RULE: Test every interface before reporting completion.** The user requires that all APIs and frontend features must be individually tested (not just coded) before declaring the task done. A feature that has not been verified with a real API call or UI interaction is not complete.

### Pre-Report Gate

Before notifying the user that a task is complete:

- [ ] Every API endpoint tested with curl or equivalent (not just assumed working)
- [ ] Error paths tested (invalid ID, missing params, edge cases)
- [ ] Frontend connects to real API, not mock data (verify in browser)
- [ ] Each UI interaction works: dropdown loads, checkboxes toggle, submit triggers request
- [ ] Page renders correctly after API response
- [ ] All states accounted for: loading, success, error, empty
- [ ] Logs written and verifiable for each endpoint (check `api_{date}.log`)

### Demo-Readiness Checklist

Before calling a system "demo-ready":

- [ ] All 5-10 demo cases produce reasonable output
- [ ] Knowledge base returns correct data for each case
- [ ] LLM fallback works when KB is insufficient
- [ ] Each case completes in under 30 seconds (API) or 2 minutes (local LLM)
- [ ] Error states are handled (no raw Python tracebacks)
- [ ] Disclaimer/medical notice visible on every output
- [ ] Demo can be reset to clean state between runs
- [ ] Works in presentation mode (no terminal interaction needed)

## Risk Computation Engine Design

### Sources of Risk Identification

Aggregate from multiple input sources. Each source contributes "hits" to risk IDs. Sort by: hit count (desc) → risk score (desc). Display top 5.

| Source | Example | Implementation |
|--------|---------|---------------|
| **Disease names** | 糖尿病 → R010 | Disease-to-risk mapping dict |
| **Quick type** | 入睡困难 → R001 | Type-to-risk mapping dict |
| **Key indicators** | 夜醒≥3次 → R004 | Indicator-value-to-risk dict |
| **Free-text keywords** | "打鼾" → R006 | Keyword scan array |
| **Medications** | 安眠药 → R019 | Med-to-risk mapping dict |
| **Questionnaire scores** | ISI≥15 → R001 | Score threshold → risk IDs |

### Deduplication + Sorting

```python
# 1. Collect all hits: {risk_id: {count: N, sources: [tags...]}}
# 2. Add risk metadata: name, level (高/中/低), score (0-100)
# 3. Compute priority:
#    priority = 0 if score >= 80 else 1 if score >= 65 else 2
# 4. Sort: count desc → score desc
# 5. Slice top 5

def compute_priorities(hits):
    result = []
    for rid, info in hits.items():
        risk = RISK_DB[rid]
        result.append({
            'risk_id': rid,
            'name': risk.name,
            'count': info.count,
            'sources': list(set(info.sources)),
            'score': risk.score,
            'level': risk.level,
            'priority': 0 if risk.score >= 80 else 1 if risk.score >= 65 else 2
        })
    result.sort(key=lambda r: (-r['count'], -r['score']))
    return result[:5]
```

### Contraindication Display

Each risk may have a contraindication note. Show it inline below the risk card. Source contraindications from domain database fields (e.g., `plan.contraindications`, drug-interaction notes, condition-specific safety notes, and music-specific cautions like "耳鸣者慎用低频音乐").

```html
<div class="risk-card">
  <div class="risk-name">🔴 夜间低血糖相关觉醒</div>
  <div class="risk-score">高 · 命中3次</div>
  <div class="risk-detail">血糖波动致自主神经激活觉醒</div>
  <div class="risk-source">来源：疾病：2型糖尿病、用药：降糖药</div>
  <div class="contra-note">⚠️ 禁忌：睡前使用长效降糖药需咨询医生调整方案</div>
</div>
```

Store contraindications as a flat lookup dict keyed by risk_id, condition name, or music_id. Only show when the relevant item is in the result set. Keep the note actionable and simple.

### Music Recommendation + Playable Link Output

When a treatment plan references music (via `music_ids` field, comma-separated), query the music library table for details and generate playable output.

**Query pattern:**
```sql
SELECT music_id, music_name, composer, tempo, sleep_phase_target, effect_mechanism
FROM dim_ec_elder_sleep_music
WHERE music_id IN ('M001','M003','M017')
```

**Display format (shown below each treatment plan):**
```html
🎵 推荐音乐：
  · 月光奏鸣曲（贝多芬 · BPM 65 · 入睡期）
    心理放松，降低焦虑
    🔗 <a href="search-url" target="_blank">试听</a>
  · 摇篮曲（勃拉姆斯 · BPM 70）
    🔗 <a href="search-url" target="_blank">试听</a>
```

**Playable link strategy (database typically has no URL field):**
| Strategy | When to use | Implementation |
|----------|-------------|---------------|
| Auto-search link | Demo default | Construct YouTube/B站 search URL from `music_name + composer` |
| DB URL field | Production | Add `url` column to music table, populate manually |
| Local audio files | Offline demo | Download mp3 to project dir, use `file://` or relative paths |

**Demo link construction (no DB URL):**
```javascript
function getMusicSearchUrl(name, composer) {
  const query = encodeURIComponent(`${name} ${composer} 助眠 睡眠`);
  return `https://www.youtube.com/results?search_query=${query}`;
}
```

### Full Output Display Structure (User-Facing)

The final output shown to the user should follow this structure:

```
🏥 {长者姓名} · {年龄}岁 · {性别}
─────────────────────────────
疾病：{疾病列表}
失眠评估：{失眠类型}（{单类型/混合型}）
─────────────────────────────
🔴 {风险1名称}（{等级} · 来源：疾病/失眠评估/用药）
   → {方案1名称}（{周期}）
      方案说明：{intervention_method}
      ⚠️ 禁忌：{contraindications}
      🎵 推荐音乐：
         · {音乐名}（{作曲家} · BPM {tempo}）
           🔗 试听链接
   → {方案2名称}
      ...

🟡 {风险2名称}
   → {方案3名称}
      ...

─────────────────────────────
⚠️ 本建议仅供参考，具体请遵医嘱
```

If the music table has no URL field, use auto-generated search links for demo (Strategy A above). Note this limitation and the need for a URL column for production use.

### Risk Selection UX Pattern

When a user selects a sleep type (快速分型), show the candidate risks for confirmation:

| Scenario | Risk Display | User Action |
|----------|-------------|-------------|
| **Single type selected** | Show risks with checkboxes, all pre-checked | User can uncheck non-applicable items. If none unchecked, all are used. |
| **Multiple types (mixed)** | Same: show combined deduplicated risk list, all pre-checked | Same: user can uncheck any items. |
| **User touches nothing** | Default = all matched risks are used | No action needed — proceed with full set. |

**Rationale:** Never auto-assign risks without user confirmation. Even in single-type mode, show the list for review. This educates the user about the risk taxonomy and prevents incorrect recommendations from stale/cached mappings.

**Implementation note:** The risk confirmation section appears inline below the type cards after selection, not in a separate modal or step.

### Disease → Risk Auto-Mapping

#### Approach A: Manual Mapping Dict (When No DB Table Exists)

When the `disease` table has granular `sleep_issues` (e.g., "夜间多尿,入睡困难,片段化睡眠") and the `risk` table has coarse `sleep_issue_name` (e.g., "夜醒", "入睡困难", "早醒", "呼吸障碍", "REM异常", "节律紊乱"), build an explicit mapping table from granular terms to coarse categories.

**Why not text matching:** Direct LIKE match fails — only 3 of 105+ terms overlap with risk categories. See `references/disease-to-risk-auto-mapping.md` for the full 200+ entry lookup dict.

**Pipeline:** disease → split sleep_issues → map each term to category → deduplicate → query risk table → query plan table.

#### Approach B: DB Mapping Table (Preferred, Check First)

**Always check for an existing DB mapping table before building a manual dict.** Many production data models already have a disease→risk relationship table with proper prioritization.

**Pattern:** `dim_ec_elder_disease_risk_map`
```sql
SELECT m.risk_id, m.map_type, m.map_priority,
       r.risk_score, r.recommendation_priority
FROM disease_risk_map m
JOIN risk r ON m.risk_id = r.risk_id
WHERE m.disease_id IN ({placeholders})
ORDER BY m.map_priority ASC, r.recommendation_priority ASC, r.risk_score DESC
```

**Key fields to look for:**
| Field | Meaning | Sorting |
|-------|---------|---------|
| `map_type` | primary / secondary / possible | Primary first |
| `map_priority` | Numeric order within type | Lower = higher priority |
| `risk_score` | Severity score (0-100) | Higher = more urgent |
| `recommendation_priority` | Intervention urgency | Lower = more urgent |

**Deduplication pattern:**
```python
seen: set[str] = set()
ordered: list[str] = []
for row in rows:
    rid = row["risk_id"]
    if rid not in seen:
        seen.add(rid)
        ordered.append(rid)
    if len(ordered) >= top_n:
        break
return ordered
```

**When to use which:**
- **DB table exists** → Always use Approach B. It's what the data model is designed for.
- **No DB table** → Use Approach A with manual mapping dict.
- **DB table exists but incomplete** → Hybrid: use DB table as primary, fall back to manual mapping for unmapped diseases.

### Sleep Type → Risk ID Mapping (Frontend)

When the frontend collects sleep type selections (入睡困难, 维持困难, 早醒, 打鼾/呼吸, 节律紊乱) and sends them to the backend as `risk_ids`, use a static mapping table:

```javascript
const TYPE_RISK_MAP = {
  'sleepLatency': ['R001','R002','R011','R016'],
  'nightWake':    ['R004','R005','R008','R009','R010'],
  'earlyWake':    ['R003','R002'],
  'snoring':      ['R006','R007'],
  'rhythm':       ['R014','R013'],
};

function getRiskIds() {
  const ids = new Set();
  Array.from(selectedTypes).forEach(t => {
    (TYPE_RISK_MAP[t] || []).forEach(rid => ids.add(rid));
  });
  return Array.from(ids);
}
```

The backend then queries plans directly by risk_id: `SELECT * FROM plan WHERE risk_id IN (...)`. This keeps mapping logic in the frontend and backend simple and traceable.

## Agent Chat Interface Pattern

For domain AI agents that need both structured input (form) and free-form conversation, use a **dual-mode frontend + backend chat endpoint** pattern.

### Architecture

```
左侧: 结构化表单                     右侧: 聊天界面
┌─────────────────────┐    ┌──────────────────────────┐
│ 长者选择 dropdown    │    │ 💬 智能体名称              │
│ 疾病分类二级树       │    │ ──────────────────────── │
│ 失眠类型卡片         │    │ 🤖 欢迎消息...            │
│ 禁忌症复选框         │    │ 👤 用户输入问题            │
│ 用药复选框           │    │ 🤖 专业回答 (基于上下文)   │
│                     │    │                          │
│ [生成评估报告]       │    │ [输入框............] [发送] │
└─────────────────────┘    └──────────────────────────┘
         │                           │
         └───────────┬───────────────┘
                     │
              POST /api/agent/chat
                     │
         ┌───────────▼───────────┐
         │  收集表单上下文       ← elder_id, disease_ids, risk_ids, meds
         │  拼接 system prompt   ← 当前上下文 + 数据集描述
         │  调 LLM (qwen-turbo)  ← 快速响应 7-10s
         │  返回回复             ← 格式友好的文本
         └───────────────────────┘
```

### Multi-Turn Conversation Pattern

For demo scenarios, implement in-memory conversation history rather than persistent storage. This keeps the implementation simple while providing coherent multi-turn dialogue.

**Design decisions:**
- History lives in the browser (JavaScript array), not on the backend
- Each request sends the last N rounds of history with the message
- No session management, no database storage
- Refresh/close page → history naturally resets (correct for demo)

**Frontend:**
```javascript
var chatHistory = [];

function sendChat() {
  chatHistory.push({role: "user", content: text});
  addMsg("user", text);

  fetch("/api/agent/chat", {
    method: "POST",
    body: JSON.stringify({
      message: text,
      history: chatHistory.slice(-10),  // last 10 rounds
      context: gatherFormContext()
    })
  })
  .then(r => r.json())
  .then(data => {
    chatHistory.push({role: "assistant", content: data.data.reply});
    addMsg("agent", data.data.reply);
  });
}
```

**Backend (inject history between system and current message):**
```python
class AgentRequest(BaseModel):
    message: str
    history: list[dict] = []
    context: dict = {}

messages = [
    {"role": "system", "content": system},
]
for h in req.history:
    if "role" in h and "content" in h:
        messages.append({"role": h["role"], "content": h["content"]})
messages.append({"role": "user", "content": req.message})
```

**Context window limit:** Keep last 10 rounds (user+assistant pairs = ~20 messages). Beyond that, the prompt gets too long and degrades quality. The slice(-10) on the frontend handles this.

**When to persist history:** Only when users need to return to previous sessions. For demos, in-memory is sufficient and avoids cleanup complexity.

### Backend Implementation (Plumbing Layer)

```python
class AgentRequest(BaseModel):
    message: str
    context: dict = {}
    history: list[dict] = []

@app.post("/api/agent/chat")
def agent_chat(req: AgentRequest):
    log("INFO", "AGENT", f"用户输入: {req.message}",
        {"context": req.context, "history_len": len(req.history)})
    try:
        from ai_tool.agent import agent_chat as agent_run
        result = agent_run(req.message, req.context, req.history)
        return {"code": 0, "data": {"reply": result["reply"]}}
    except Exception as e:
        return {"code": 0, "data": {"reply": f"异常: {str(e)}"}}
```

### Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Model | qwen-turbo (7-10s) | Fast enough for chat, < glm-5 (51s) |
| Context gathering | Collect from form state | User doesn't need to re-type everything |
| History storage | Frontend JS array (no persistence) | Simple, resets on page close — correct for demo |
| History limit | Last 10 rounds | Prevents context bloat |
| History placement | Between system and current user message | Maintains conversation coherence |

### When to Use

- Systems where users need to ask ad-hoc questions alongside structured form input
- Demos where presenters want to showcase "the agent understands data" and handles follow-ups
- Transition from form-only to full conversational agent (step 2/3 in evolution)

### When NOT to Use

- Pure form-based workflows (chat adds unnecessary complexity)
- Production systems needing cross-session memory (need database for persistence)
- Long conversations (10+ rounds degrade due to context window)

### Concrete Implementation: `ai_tool` Framework

For a production-ready implementation of the agent chat pattern — with skill registry, intent classification (keyword + LLM fallback), parameter extraction, MCP server/client, and full FastAPI integration — see `references/agent-skills-mcp-framework-pattern.md`. This covers the complete `ai_tool/` directory structure, three-stage pipeline, and all pitfalls encountered during the 康养睡眠评估 project.

## Pipeline Pattern: Disease → Risk → Plan → Music

For domain agent systems where data flows through a pipeline of dimension tables, structure the backend as a clean pipeline with each stage encapsulated in its own module.

### Architecture

```
backend/
├── sleep_pipeline.py            # Pipeline orchestrator
├── sleep_risk.py                # Disease→risk derivation
├── sleep_contraindication.py    # Contraindication filtering
├── sleep_music.py               # Music matching by sleep phase
└── ai_tool/skill_helpers.py     # Bridge pipeline to skills
```

### Pipeline Flow

```
disease_ids (from user)
    │
    ▼
sleep_risk.py: resolve_risk_ids()
    ├── Query dim_ec_elder_disease_risk_map + dim_ec_elder_sleep_risk
    ├── Sort by: map_type(primary→secondary→possible) → map_priority → recommendation_priority → risk_score
    ├── Dedup + top_n
    └── Returns (risk_ids, source_label)
    │
    ▼
sleep_pipeline.py: query plans
    ├── SELECT * FROM plan WHERE risk_id IN (...)
    └── matched_plans
    │
    ▼
sleep_contraindication.py: filter
    ├── normalize_elder_contraindications(ids, names, custom_notes)
    ├── filter_plans_by_contraindications(plans, rules) → (kept, excluded)
    └── should_block_music(rules) → (blocked, notice)
    │
    ▼
sleep_music.py: pick music
    ├── pick_music_for_matched_plans(kept_plans, limit, per_plan)
    ├── Parse each plan's sleep_phase_target → match by sleep_phase_code
    ├── Random pick from matching music
    └── Returns [{music_id, name, category, url}]
    │
    ▼
return {diseases, risks, plans, excluded_plans, contraindications, music, steps}
```

### When to Use This Pattern

- The data has a clear entity chain (A→B→C→D) across dimension tables
- Each stage adds/enriches/filters data (not just passes through)
- You need traceability at each pipeline step (logging each stage)
- Multiple consumers need the pipeline output (API + agent skills + reports)

### When NOT to Use

- Simple CRUD queries (just expose endpoints)
- All data in a single table (no chain needed)

### Integration with Skills

Bridge the pipeline to the agent's skills using a helper module (`skill_helpers.py`):

```python
from sleep_pipeline import run_sleep_recommendation_pipeline

def pipeline_skill(disease_ids, risk_ids, contraindications, ...):
    return run_sleep_recommendation_pipeline(
        disease_ids=disease_ids,
        risk_ids=risk_ids,
        contraindication_ids=contra_ids,
        contraindications=contra_names,
        custom_notes=custom_notes,
        top_n=5, music_limit=5
    )
```

## Contraindication Management Pattern

When domain plans have contraindication rules that must filter results, implement a dedicated module for parsing, matching, and filtering.

### Architecture

A contraindication is any condition (patient-specific or medication-specific) that makes a recommended plan unsuitable. Each plan in the database may have a `contraindications` field listing conditions that exclude it.

### Rule Structure

```python
# User's contraindication sources
contra_ids = ["CT01", "CT03"]     # Checkbox selections (type: list[str])
contra_names = ["听力障碍"]        # Manual text entries (type: list[str])
custom_notes = "有癫痫史"          # Free-text (type: str)

# Normalized rules (for filtering)
rules = [
    {"id": "CT01", "name": "严重认知障碍"},
    {"id": "CT03", "name": "跌倒高风险"},
    {"name": "听力障碍"},
    {"name": "癫痫"},
]
```

### Filtering Logic

```python
def filter_plans_by_contraindications(plans, rules) -> (list, list):
    kept, excluded = [], []
    for plan in plans:
        plan_contra = str(plan.get("contraindications") or "")
        matches = [r for r in rules if r["name"] in plan_contra]
        if matches:
            excluded.append(plan)       # plan is excluded
        else:
            kept.append(plan)           # plan passes
    return kept, excluded
```

### Music Blocking

Some contraindications (e.g., hearing impairment, tinnitus) make music recommendation inappropriate entirely. The pipeline should check and skip music:

```python
BLOCK_MUSIC_KEYWORDS = ["听力障碍", "耳鸣", "严重认知障碍"]
```

### Pitfalls

1. **Field format mismatch** — Plan contraindications may be comma-separated VARCHAR, while user selections are checkbox IDs. Normalize both sides before matching.
2. **Partial match traps** — A plan contraindication of "心脏病" matches user "严重心脏病". Use substring matching, not exact equality.
3. **Custom notes garbage** — Free-text `custom_notes` field may contain irrelevant text. Only match against known contraindication names.
4. **Music block vs plan block** — Some contraindications block music but not plans (e.g., "听力障碍"). Keep two separate exclusion lists.
5. **Empty contraindication field** — Plan `contraindications` column may be NULL or empty string. Treat as "no restrictions."

## Frontend Music Playback Pattern

When displaying recommended music from a database that includes playable URLs (`local_play_url` or similar), add inline play buttons and an HTML5 `<audio>` player.

### Backend Music Query

```python
music = query("SELECT music_id, music_name, local_play_url FROM music_table LIMIT 3")
recommended_music = [{
    "music_id": m["music_id"],
    "name": m["music_name"],
    "url": m.get("local_play_url") or "",
} for m in music]
```

### Frontend Rendering

```html
<div id="chatMessages">
  ...
  <!-- Each music item: -->
  <div>
    <span>🎵 ${m.name}</span>
    <button onclick="playMusic('${m.url}','${m.name}')">▶ 播放</button>
  </div>
</div>

<!-- Audio player (fixed bottom-right, hidden initially) -->
<audio id="musicPlayer" controls style="display:none;position:fixed;bottom:20px;right:20px;width:280px;z-index:999;"></audio>
```

```javascript
function playMusic(url, name) {
  var player = document.getElementById("musicPlayer");
  player.src = url;
  player.style.display = "block";
  player.play();
}
// Auto-hide on end:
document.addEventListener("DOMContentLoaded", function() {
  document.getElementById("musicPlayer").addEventListener("ended", function() {
    this.style.display = "none";
  });
});
```

### Pitfalls

1. **CORS —** MP3 server (`10.6.17.50:9003`) needs `Access-Control-Allow-Origin: *` or the browser blocks playback from `file://` origin. If playback fails, check browser console for CORS errors.
2. **Undefined URL —** If `local_play_url` is NULL/empty, hide the play button entirely (`${m.url ? `<button>...</button>` : ''}`).
3. **Player stay visible —** Auto-hide on `ended` event to avoid accumulating stale players on the page.
4. **Format compatibility —** Ensure the MP3 server serves files with correct MIME type (`audio/mpeg`). Some servers serve as `application/octet-stream` which browsers refuse.

## Communication-First Workflow: 先沟通再动手（Rule #1）

> **用户明确要求：先问清楚方案，等用户同意再行动。** 不要自行实现后再通知用户。

Before writing any code for a new feature, follow this sequence:

1. **确认需求，描述方案，等回复。** 不要问"要不要做"，直接给出设计思路和备选方案。用户看到方案后会告诉你"做"或"不做"。
2. **呈现2-3个方案对比**，标注各自的优缺点和代价（时间/复杂度/效果）。
3. **等用户说"做"再动手。** "跑吧"、"好"、"就这样" = 可以执行。用户没说同意 = 不要动。
4. **先沟通不改。** 讨论设计阶段不要写任何代码。
5. **边界清晰：读东西不需要问。** 查看已有文件、查日志、查数据库结构这些可以直接做，无需问"我能看吗"。

### 区分测试 vs 开发

- **测试：不需要问，直接测。** 接口写完了直接 curl 验证，功能做完了直接浏览器测试。问"我能测吗"会被嫌弃。
- **开发：先沟通再写。** 新功能做之前先说方案，等同意。

### 信号词

| 用户说 | 含义 | 正确做法 |
|--------|------|----------|
| "我想..." / "能不能..." | 需求表达 | 听需求，出方案，等回复 |
| "跑吧" / "好" / "开始吧" | 同意执行 | 立即执行，不啰嗦 |
| "看看" / "查一下" | 查询需求 | 直接查，不解释 |
| 沉默或直接说技术细节 | 期望你已经有方案 | 快速描述方案摘要，等确认 |

This avoids rework and builds trust. Users will forgive a slower start more than wasted effort on the wrong implementation.

## Pitfalls

1. **LLM hallucination in healthcare** — Always use RAG constraint. Never let the LLM free-generate drug names or dosages not in the KB.
2. **Demo-day network failure** — Cache knowledge base locally. If using API, have a local Ollama 7B as fallback.
3. **MCP server not starting** — Check port conflicts. Use `hermes mcp test NAME` to debug connectivity.
4. **Skill loading order matters** — If Skill B depends on Skill A's output, ensure the prompt or orchestration layer loads them in order.
5. **MySQL connection from MCP** — Use connection pooling; the MCP server runs persistently during a demo session. Don't open/close connections per request.
6. **JSON escaping in write_file** — Use the write_file tool, not terminal heredocs, for JSON payloads. Avoid shell interpolation issues.
7. **Chinese encoding in terminal** — Ensure terminal supports UTF-8; set `PYTHONIOENCODING=utf-8` on Windows.
8. **Port conflict on restart** — Windows holds TCP ports after process kill. Run `powershell -c "Stop-Process -Id <PID> -Force"` or `taskkill /F /PID <pid>` before restarting uvicorn. Check with `netstat -ano | grep ":8000"`.
9. **file:// CORS** — Opening HTML from local file system sends `Origin: null`. FastAPI's `allow_origins=["*"]` handles this, but if the server is behind a proxy, check proxy headers too.
10. **Model benchmark with actual prompt** — A model that responds in 2s to "say hi" may take 50s with a full medical assessment prompt. Always benchmark with production-like prompts before committing. qwen-turbo: 7s full prompt; qwen-plus: 23s; glm-5: 51s.
11. **Mandatory testing before reporting done** — The user's explicit, repeatedly emphasized rule: "你除了是开发，还是测试。功能写完后，需要自己测试。测试通过后，再通知我。" Do not consider a task complete until every API endpoint and frontend interaction has been individually tested with real data and verified in the browser/console. Only say "done" after test results are confirmed. Check the "Pre-Report Gate" checklist in the Verification section above.
12. **Intent keyword overlap with everyday language** — When building keyword-based intent classification, avoid single-character or overly common words. "听" fires on "听我说", "睡" fires on "你睡了吗", "病" fires on generic uses. Use 2-3 character compound keywords: "听音乐", "睡不着", "疾病信息". See references/agent-skills-mcp-framework-pattern.md for details.
13. **Python __pycache__ stale imports** — After editing Python files in a subpackage (e.g., `ai_tool/skills/all.py`), the old `.pyc` cache may be loaded instead of the new `.py` file. Clear all `__pycache__` directories before restarting: `import shutil; shutil.rmtree(.../__pycache__)`. This is especially critical on Windows where file timestamps may not trigger cache invalidation reliably.
17. **Music column naming varies** — The music table's category column may be named `music_category`, `music_subcategory`, or `music_type`. Always run `DESC table` before writing queries. Don't assume.
18. **datetime in DB query results** — `dict(r)` on Doris rows includes `create_time`/`update_time` as Python `datetime` objects, which fail `json.dumps()`. Use `_safe(r)` from `references/python-db-datetime-serialization.md` before returning or logging.
