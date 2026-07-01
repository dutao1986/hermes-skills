# AI-Native Data Warehouse Design

> Principles for designing data models that are "understood, recalled, reasoned, and recommended by AI" — not just "stored for statistics."

---

## Core Mindset Shift

| Traditional DW | AI Data Warehouse |
|----------------|------------------|
| Designed for statistics (SUM, COUNT, GROUP BY) | Designed for understanding, recall, reasoning, recommendation |
| VARCHAR labels | Tag ID + relationship tables |
| `LIKE '%condition%'` | `tag_id JOIN rel_xxx_tag` |
| Wide flat tables | Decomposed dimensions + bridges |
| "Store it" | "Will AI understand it?" |

---

## Anti-Pattern: Tags as Comma-Separated Strings

### What not to do

```sql
senior_label    VARCHAR(255)  -- '高血压,糖尿病,跌倒风险'
disease_type    VARCHAR(500)  -- '高血压,糖尿病'
exercise_restrictions VARCHAR(500) -- '无,心脏不适需注意'
```

These are **"comma-joined text"**, not AI-usable fields.

### Four Problems

| Problem | Example | Consequence |
|---------|---------|-------------|
| **No standardization** | `高血压` / `患有高血压` / `血压偏高` / `hypertension` → AI treats as different terms | Tag chaos, inaccurate stats, unstable recommendations |
| **No real profile** | AI needs `{"disease_tags": [1001, 1002]}` not `"高血压,糖尿病"` | Can't build structured user profiles |
| **No smart recommendation** | Recommendation requires `tag_id JOIN` not `LIKE '%高血压%'` | Rule matching is fragile and non-extensible |
| **No vector recall / RAG** | Embedding granularity is polluted | Can't do precise semantic retrieval |

---

## Correct Pattern: Tag Dimension + Relationship Tables

### 1. Tag Dimension Table (standard center)

```sql
CREATE TABLE dim_health_tag (
    tag_id      INT PRIMARY KEY,
    tag_name    VARCHAR(100) NOT NULL,
    tag_type    ENUM('disease','risk','diet','exercise','sleep','emotion'),
    description VARCHAR(500)
);
```

| tag_id | tag_name | tag_type |
|--------|----------|----------|
| 1001 | 高血压 | disease |
| 1002 | 糖尿病 | disease |
| 2001 | 跌倒高风险 | risk |
| 3001 | 低盐饮食 | diet |

### 2. Many-to-Many Relationship Tables (AI core)

**Elder → Tags:**
```sql
CREATE TABLE rel_elder_health_tag (
    elder_id    VARCHAR(32) NOT NULL,
    tag_id      INT NOT NULL,
    source      VARCHAR(50),   -- 'diagnosis' / 'assessment' / 'medication'
    created_at  DATETIME,
    PRIMARY KEY (elder_id, tag_id)
);
```

**Plan/Course → Tags:**
```sql
CREATE TABLE rel_plan_tag (
    plan_id     VARCHAR(32) NOT NULL,
    tag_id      INT NOT NULL,
    relevance   DECIMAL(3,2),  -- 0.0 - 1.0, how relevant this tag is
    PRIMARY KEY (plan_id, tag_id)
);
```

### How AI Uses This at Runtime

```
User: "What exercise is suitable for an elderly person with hypertension?"

  Step 1: Parse → tag_id = 1001 (高血压)
  Step 2: Recall → SELECT plan_id FROM rel_plan_tag WHERE tag_id = 1001
  Step 3: Filter → join with elder's other tags (fall risk, age, cognition)
  Step 4: Infer → LLM generates personalized recommendation
```

Compare to the old way:

```sql
-- OLD (brittle, can't scale)
WHERE course_tags LIKE '%高血压%'

-- NEW (precise, extensible)
SELECT p.* FROM plans p
JOIN rel_plan_tag r ON p.plan_id = r.plan_id
WHERE r.tag_id = 1001
```

---

## Staged Evolution Path

Don't attempt a full refactor. Evolve incrementally.

### Phase 1: VARCHAR Tags (Quick Data Build)

```sql
-- Acceptable for fast iteration
senior_label VARCHAR(255)  -- '高血压,糖尿病'
```

- ✅ Ship fast
- ❌ Not AI-usable
- Target: get the data in the warehouse

### Phase 2: Tag Dimension + Relationship Tables

```sql
CREATE TABLE dim_health_tag;
CREATE TABLE rel_elder_health_tag;
```

- ✅ AI can now do structured matching
- 👷 Migrate existing VARCHAR tags: parse → deduplicate → insert into rel table
- Add tag types progressively: disease → risk → exercise → diet → sleep → emotion

### Phase 3: Embedding + RAG + Vector Retrieval

- Generate embeddings for tags and entities
- Build a vector index for semantic similarity search
- Enable: "Find plans similar to this elder's profile, even without exact tag match"

---

## Application to Domain AI Agent Projects

### In the 1号项目 (Elderly Disease + Insomnia System)

The existing Doris dimension tables (`dim_ec_elder_disease_sleep`, `dim_ec_elder_sleep_plan`, `dim_ec_elder_sleep_risk`, `dim_ec_elder_sleep_music`) are already in **Phase 2 shape** — they have structured IDs and relationships. The gap is:

```
Current:  disease_id + plan_id + risk_id + music_id  (separate lookups)
Target:   unified tag bridge tables

rel_ec_elder_disease_tag
| elder_id | disease_id | tag_id |
rel_ec_plan_tag
| plan_id  | tag_id     |
```

Adding these bridge tables would allow:
- Cross-domain recommendations: "this plan addresses BOTH the diabetes risk AND the insomnia type"
- Vector-optimized lookups when scaling to thousands of elders
- ML-based personalization without rewriting query logic

### When to Skip This Pattern

- **< 10 entities** across few categories → simple multi-select suffices
- **No AI layer** (pure reporting/BI only) → standard star schema is fine
- **Free-text queries only** with no structured matching → RAG on raw documents may be adequate

---

## References

- Original discussion: `智能建模.txt` (desktop file from 2026-05-29)
- Inspired by: AI-ready data architecture patterns for healthcare/康养 domains
