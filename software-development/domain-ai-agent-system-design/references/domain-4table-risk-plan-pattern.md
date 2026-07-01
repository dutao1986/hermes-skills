# 4-Table Domain Model Pattern: Disease → Risk → Plan → Intervention

> Canonical pattern for healthcare/elderly-care domain AI agents. Based on a production 康养 data platform with Doris/StarRocks dimension tables.

## Table Role Chain

```
dim_disease_sleep          ×××  WHAT conditions exist and how they affect sleep
       │
       ▼
dim_sleep_risk             ×××  WHAT risks those conditions create
       │
       ▼
dim_sleep_plan             ×××  WHAT interventions address those risks (links to music)
       │
       ▼
dim_sleep_music            ×××  WHAT audio content supports those interventions
```

Each table is a **dimension** (lookup dictionary), not a fact table. Facts (elderly-level records) would be separate tables.

## Table 1: Disease-Sleep Impact

**Purpose:** Map ICD-10 coded diseases to their sleep impact patterns.

**Typical fields:**
| Field | Example | Purpose |
|-------|---------|---------|
| `disease_id` | `I10`, `E11`, `G20` | ICD-10 code |
| `disease_name` | 原发性高血压, 2型糖尿病 | Display name |
| `disease_category` | 心血管, 内分泌, 神经系统 | Grouping |
| `sleep_issues` | 夜间多尿,入睡困难,片段化睡眠 | Comma-separated list |
| `mechanism` | 夜间交感神经活性增高与血压昼夜节律异常 | Pathophysiology explanation |
| `risk_level` | 高/中/低 | Default risk priority |
| `intervention_suggestions` | 限盐限酒,规律运动,优化降压服药时间 | General guidance |

**Key design considerations:**
- ICD-10 codes are the stable join key — never use plain text disease names
- One disease can affect multiple sleep dimensions (listed in `sleep_issues`)
- `mechanism` field provides the "why" for LLM-generated explanations
- Cover ~30+ common diseases for good demo coverage

## Table 2: Sleep Risk Dictionary

**Purpose:** Define a fixed set of sleep risks (40-50) that can be identified from multi-source data.

**Typical fields:**
| Field | Example | Purpose |
|-------|---------|---------|
| `risk_id` | `R001`, `R006`, `R019` | Stable identifier |
| `risk_name` | 心理生理性入睡困难风险, OSA风险 | Display name |
| `risk_category` | 入睡风险, 夜醒风险, 呼吸风险 | Grouping |
| `sleep_issue_code` | `1`=入睡困难, `2`=夜醒, `3`=早醒 | Maps to sleep problem taxonomy |
| `default_risk_level` | 高/中/低 | Priority for intervention |
| `risk_score` | 70 (0-100) | Numeric priority score |
| `risk_description` | 上床后清醒时间延长,对睡眠结果过度关注 | What this risk means |
| `risk_reason` | 条件性觉醒、睡前反刍 | How it develops |
| `risk_triggers` | 应激事件,睡前咖啡因 | What worsens it |
| `recommendation_priority` | `1` (higher = more urgent) | Processing order |
| `source_type` | 指南/文献/专家规则 | Evidence level |
| `source_ref` | AASM insomnia guideline | Verifiable citation |

**Key design considerations:**
- `risk_id` is referenced by: plans, detection rules, questionnaire score mappings
- Each risk has a `recommendation_priority` — when multiple risks are identified, sort by this for output
- Default `risk_level` can be overridden by patient-specific factors (age, comorbidities)

## Table 3: Intervention Plan Dictionary

**Purpose:** Define standard intervention plans (40-50) that map to one or more risks.

**Typical fields:**
| Field | Example | Purpose |
|-------|---------|---------|
| `plan_id` | `P001`, `P007`, `P030` | Stable identifier |
| `risk_id` | `R001`, `R006` | FK to risk table (one plan may address multiple risks) |
| `plan_name` | CBT-I刺激控制方案, OSA筛查转诊 | Display name |
| `plan_type` | 行为干预, 安全干预, 音乐干预 | Category |
| `target_sleep_issue_code` | `1`=入睡困难, `2`=夜醒 | Problem it addresses |
| `intervention_goal` | 缩短入睡时间 | What it aims to achieve |
| `intervention_method` | 仅困倦时上床；卧床约20分钟仍清醒则离床 | Detailed steps (full text) |
| `intervention_cycle` | 28天 | Duration |
| `recommended_time_window` | 睡前30分钟 | When to do it |
| `frequency` | 每日1次 | How often |
| `duration_minutes` | 30 | Per-session duration |
| `applicable_population` | 轻中度入睡困难老人 | Who it's for |
| `contraindications` | 严重认知障碍需照护者协助 | Who should NOT use this |
| `attention_notes` | 跌倒高风险者离床需开夜灯 | Safety warnings |
| `music_ids` | `M001,M003` | FK to music table (comma-separated) |
| `evidence_level` | 指南/RCT/文献/专家规则 | Strength of evidence |
| `source_ref` | AASM insomnia guideline | Verifiable citation |

**Key design considerations:**
- One `risk_id` → multiple `plan_id`s (a risk may need a care bundle, not a single action)
- Plans are ordered by `evidence_level` (guideline > RCT > literature > expert rule)
- `contraindications` and `attention_notes` are critical for LLM safety — if the LLM outputs a plan, it MUST include these
- `music_ids` provides cross-table linking — can also be a JSON array in some implementations

## Table 4: Music/Content Intervention Dictionary

**Purpose:** Define audio/music content (60+ entries) that supports sleep plans.

**Typical fields:**
| Field | Example | Purpose |
|-------|---------|---------|
| `music_id` | `M001`, `M045` | Stable identifier |
| `music_name` | 月光奏鸣曲, 角调养肝乐 | Display name |
| `composer` | 贝多芬, 中医五音 | Artist/source |
| `music_type` | 古典, 轻音乐, 自然音, 冥想音乐, 中医五行 | Category |
| `tempo` | 65 (BPM) | Tempo — lower is better for sleep |
| `sleep_phase_code` | `1`=入睡期, `2`=深睡期, `3`=REM | Best phase to play |
| `effect_mechanism` | 心理放松,降低焦虑 | How it works (for LLM explanation) |
| `sleep_diseases_code` | `1,2` (入睡困难,夜醒) | Which sleep problems it addresses |

**Key design considerations:**
- Music is linked from plans via `music_ids` — the chain is: patient → risks → plans → music
- `tempo` < 70 BPM = sleep-promoting; clinical evidence supports this threshold
- Chinese medicine music (五音疗法: 宫商角徵羽) is a common specialized category for elderly care

## How the Four Tables Work Together

### A complete query chain (pseudocode)

```python
def generate_recommendation(disease_codes, sleep_description):
    # Step 1: Get diseases that match the patient's conditions
    diseases = query("SELECT * FROM dim_disease_sleep WHERE disease_id IN :codes", codes)
    
    # Step 2: For each disease, get the risk IDs it's associated with
    # This step may use a mapping table or rules (disease → risk)
    risk_ids = map_diseases_to_risks(diseases)
    
    # Step 3: Get risk details + sort by priority
    risks = query("SELECT * FROM dim_sleep_risk WHERE risk_id IN :risk_ids ORDER BY recommendation_priority")
    
    # Step 4: For Top N risks, get matching plans
    plans = query("""
        SELECT p.*, r.risk_name 
        FROM dim_sleep_plan p
        JOIN dim_sleep_risk r ON p.risk_id = r.risk_id
        WHERE p.risk_id IN :top_risk_ids
        ORDER BY FIELD(p.risk_id, :ordered_risk_ids), p.evidence_level
    """)
    
    # Step 5: For plans with music_ids, get music details
    music_ids = extract_music_ids(plans)
    if music_ids:
        music = query("SELECT * FROM dim_sleep_music WHERE music_id IN :music_ids")
    
    # Step 6: LLM generates natural language recommendation
    # using structured data from all 4 tables as context
    return llm.generate(
        template=RECOMMENDATION_TEMPLATE,
        context={"diseases": diseases, "risks": risks, "plans": plans, "music": music}
    )
```

### Risk identification rules (from multi-source data)

In production, risks are identified from multiple data sources, not just disease codes:

| Data Source | Example | Output Risk |
|-------------|---------|-------------|
| Questionnaires | STOP-Bang ≥ 3 | R006 (OSA risk) |
| Disease codes | ICD-10 `I50` (心衰) | R009 (心衰夜醒) |
| Medication list | 苯二氮卓类 + age ≥ 65 | R019 (安眠药风险) |
| Device monitoring | SpO2 < 88% × 3 nights | R006, R007 (呼吸风险) |
| Vital signs | 夜尿 ≥ 2×/night | R005 (夜尿风险) |

This demonstrates why the 4-table model is powerful — it decouples **risk identification** (flexible rules) from **risk definition** (stable dimension) from **intervention plans** (evidence-based lookup).

## When to Use This Pattern

✅ Patient/elderly intake and assessment
✅ Healthcare recommendation systems
✅ Wellness and sleep intervention platforms
✅ Any domain where conditions map to risks, risks map to plans

❌ Simple FAQ/knowledge base agents (over-engineered)
❌ Pure LLM chat (no structured data needed)
❌ Systems with < 10 domain entities (a single YAML file suffices)
