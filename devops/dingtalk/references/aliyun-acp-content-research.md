# Aliyun ACP Content Research Strategy

How to research MaxCompute / Flink / Hologres / ES / DataWorks topics
for daily ACP exam prep pushes when Aliyun docs are difficult to scrape.

## The Problem

Aliyun help docs (help.aliyun.com) are **JS-rendered SPA pages**.
The browser tool may return a 404 error page for deep sub-page URLs.
However, unlike many SPAs where the 404 is just a rendering artifact,
some Aliyun doc sub-pages genuinely RETURN HTTP 404 — the page title
confirms "404错误页" and the content is an actual Aliyun 404 page.

Key symptom: navigating to URLs like:
- `https://help.aliyun.com/zh/maxcompute/user-guide/sql-overview`
- `https://help.aliyun.com/zh/maxcompute/user-guide/sql-syntax-overview`
- `https://help.aliyun.com/zh/maxcompute/user-guide/create-sql-job`

All return a real 404. The only reliably navigable page is the
product root (`/zh/maxcompute/`) where the left-side TOC menu
is rendered client-side and functional.

## Verified URLs (Tested June 2026)

| URL | Result |
|-----|--------|
| `https://help.aliyun.com/zh/maxcompute/` | ✅ Works |
| `https://help.aliyun.com/zh/maxcompute/user-guide/sql-overview` | ❌ 404 |
| `https://help.aliyun.com/zh/maxcompute/user-guide/sql-syntax-overview` | ❌ 404 |
| `https://help.aliyun.com/zh/maxcompute/user-guide/create-sql-job` | ❌ 404 |

The product root page loads the left-side navigation tree as a
client-side SPA. Clicking items in the TOC navigates correctly
within the SPA. But the deep sub-page URLs are NOT valid
standalone links — they cannot be navigated to directly via
`browser_navigate`.

## Working URLs (verified)

| Product | Working URL Pattern |
|---------|-------------------|
| MaxCompute | `https://help.aliyun.com/zh/maxcompute/` |
| Flink | `https://help.aliyun.com/zh/flink/` |
| Hologres | `https://help.aliyun.com/zh/hologres/` |
| ES | `https://help.aliyun.com/zh/elasticsearch/` |
| DataWorks | `https://help.aliyun.com/zh/dataworks/` |

Sub-pages may return 404 in the browser snapshot but actually exist.
Use curl to verify the HTTP status before writing off a URL.

## Research Strategy (Priority Order)

### 1. Train on training knowledge (fastest)

The base model has extensive knowledge of Aliyun products through
its training data. For standard topics like "MaxCompute SQL syntax",
"Flink Watermark", "Hologres Binlog", the model's internal knowledge
is sufficient to write a high-quality article.

**When to use:** Topics from the official ACP exam syllabus,
standard product documentation, common exam questions.

### 2. Use curl for plain-text extraction

```bash
# Get the raw HTML (may contain useful text despite JS issues)
curl -sL "https://help.aliyun.com/zh/maxcompute/user-guide/sql-overview" \
  -o /tmp/page.html

# Extract text content (remove HTML tags)
grep -oP '(?<=<p>)[^<]+' /tmp/page.html | head -50

# Check if page actually exists (not a 404 shell)
grep -c 'notfound' /tmp/page.html
# Returns >0 → it's a 404 page
```

### 3. Browser navigation (when you need visual structure)

Navigate to the product root page (e.g., `https://help.aliyun.com/zh/maxcompute/`)
and use the **left-side menu tree** to find specific documents. This is the
only reliable way to reach sub-pages:

1. Navigate to the product root page via `browser_navigate`
2. Expand the relevant section in the left-side TOC (click the expand
   icon/arrow on parent items like "开发参考：SQL")
3. Scroll down to see the sub-item links
4. Click the specific document link in the TOC to navigate within the SPA

**Important SPA caveats:**
- The left-side TOC items that show a `generic` element (not a `link`) with
  an expand/collapse arrow need to be clicked to reveal sub-items
- The main content area (right side) may show generic product info or
  empty state — this is normal, the SPA loads content via AJAX
- Using `browser_snapshot(full=true)` after clicking TOC items may still
  show truncated content due to the SPA's lazy rendering
- The curl extraction strategy (method 2) works for verifying actual
  HTTP status of specific pages

Avoid navigating directly to deep sub-page URLs — they fail with real 404s.
Instead, go to the product root, expand the TOC tree, and click through
sections. But even this has limits: the SPA may not render all content
in the accessibility tree, so the visual content may not be extractable.

### 4. Fallback: build from core principles

If research is blocked, construct the article from:
- The standard SQL/API specification the product implements
- Known exam patterns (from training data)
- General cloud-native architecture patterns

Example: If you can't research MaxCompute UDF specifically,
write about UDF concepts in general and map them to the
MaxCompute implementation (Java UDF, Python UDF, resource
references, etc.).

## DingTalk-Specific Formatting for SQL/Code

DingTalk does NOT support language-annotated fenced code blocks.
For SQL examples in the article:

### ❌ BAD (won't render)
```
```sql
SELECT * FROM table LIMIT 10;
```
```

### ✅ GOOD (use plain code fences or indented blocks)

Plain backticks (works but may cause mobile wrap issues):
```
SELECT * FROM table
WHERE ds = '20250101'
ORDER BY id
LIMIT 10;
```

Indented 2-space blocks (preferred for mobile):
```
  SELECT * FROM table
  WHERE ds = '20250101'
  ORDER BY id
  LIMIT 10;
```

### Key rules for SQL in DingTalk
- No language specifier after opening backticks
- Keep each line under 40 characters — break long SQL across lines
- Put comments on their own line, not inline
- Keywords in UPPERCASE for readability
- Use indented blocks (2-space) for short examples
- Only use fenced blocks (```) for multi-line examples

## Topic-Specific Research Notes

### MaxCompute (Weeks 1-2)
- SQL dialect: compatible with SQL-2003, NOT MySQL/Oracle dialect
- Key differences: case-sensitive, no UPDATE/DELETE, no indexes
- Partition strategy: most common exam topic
- Best source: `https://help.aliyun.com/zh/maxcompute/user-guide/`
- Training data likely sufficient for all syntax topics

### Flink (Weeks 3)
- Based on Apache Flink with Aliyun extensions (Ververica)
- Key differences from open-source: Flink UI, platform integration
- Best source: `https://help.aliyun.com/zh/flink/`
- Time semantics and watermark are universal Flink concepts

### Hologres (Week 4)
- Aliyun's proprietary real-time data warehouse
- Combines row-store (point queries) and column-store (analytics)
- No open-source equivalent — rely more on training data
- Best source: `https://help.aliyun.com/zh/hologres/`

### Elasticsearch (Week 5)
- Based on open-source Elasticsearch
- Key Aliyun extension: automatic snapshot to OSS
- Best source: `https://help.aliyun.com/zh/elasticsearch/`
- DSL syntax is identical to open-source ES

### DataWorks (Week 6)
- Full managed data development platform
- No open-source equivalent
- Key topics: scheduling, data quality, data map
- Best source: `https://help.aliyun.com/zh/dataworks/`
- Training data likely sufficient

## When All Research Fails

If the browser AND curl fail AND training data is insufficient:

1. Check if the session has `search_files` or `session_search` —
   look for past ACP articles you've already written
2. Use `delegate_task` to spawn a subagent with different tools
3. If a topic is truly inaccessible, substitute with a related
   topic from the same week that IS accessible
4. Write the article at a framework level (concepts + principles)
   rather than with product-specific details

## Summary

```
Research strategy by environment availability:

web_search available:
  1. web_search "阿里云 MaxCompute SQL 语法"
  2. browser_navigate to product root page to verify structure
  3. Cross-reference with training knowledge

Only browser available:
  1. Navigate to product root page (/zh/maxcompute/) — NOT deep links
  2. Use left-side TOC menu: expand sections, click sub-items
  3. Deep sub-page URLs (sql-overview, create-sql-job, etc.)
     are genuine 404s — do NOT navigate to them directly
  4. Content from SPA may still be limited in accessibility tree;
     rely on training knowledge for specific product details
  5. Fall back to training knowledge

No external research tools available:
  1. Rely entirely on training data
  2. Write from first principles
  3. Keep content at the concept level
  4. Avoid product-specific details you're unsure about
```
