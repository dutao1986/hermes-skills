---
name: dingtalk
description: "DingTalk (钉钉) group robot webhook integration — push notifications, cron job self-delivery, markdown formatting, mobile optimization, content strategies, and multi-week topic planning."
version: 1.4.0
author: Hermes Agent
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [dingtalk, webhook, notification, cron, automation, content-strategy, mobile-formatting]
    related_skills: [webhook-subscriptions]
---

# DingTalk (钉钉) Group Robot Integration

Push AI-generated notifications to DingTalk groups via custom bot webhooks. Since DingTalk is not a built-in Hermes delivery platform, notifications use the **self-delivery cron pattern**: the cron job agent writes a JSON payload to a temp file, then curls it to the DingTalk webhook URL.

## Prerequisites

1. Create a DingTalk group (or use an existing one)
2. Group Settings → Smart Group Assistant → Add Robot → **Custom (Webhook)**
3. Copy the Webhook URL:
   ```
   https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN
   ```
4. **Security settings** — choose one:
   - **Custom keywords** — every message MUST contain the keyword(s) you set (e.g., "钢铁侠")
   - **Signing (加签)** — requires HMAC-SHA256 signature in every request
   - **IP whitelist** — restrict to specific source IPs

## DingTalk Markdown Formatting Rules

DingTalk supports only **basic markdown**. Common syntax that works on GitHub/GitLab will break here.

### ❌ DO NOT USE

| Syntax | Why it breaks |
|--------|---------------|
| `\| table \|` | DingTalk has NO table support — renders as raw pipe characters |
| ``` ```language ``` | Language-annotated fenced code blocks sometimes fail |
| HTML tags (`<br>`, `<div>`) | Not supported, shown as raw text |
| JSON `\\` backslash escapes | Double-escaping in write_file + curl produces visual garbage |
| Lines over 60 characters | No word-wrap in DingTalk's renderer — scrolls off screen |

### ✅ PREFERRED FORMATS

**Headers:**
```
## 大标题
▎小标题（用 ▎ 代替 ###）
```

**Lists / Tables (replacement):**
```
▸ 标题行：
  · 项目1 → 说明
  · 项目2 → 说明
  · 项目3 → 说明
```

**Code / Commands:**
```
  缩进2空格写短命令
  claude mcp add sqlite -- npx ...
  --connection-string sqlite:///db
```
Do NOT use triple backticks for short commands; use indented blocks instead.

**Emphasis:**
`参数名用反引号` **关键词用加粗**

**Separator:**
```
---  (three dashes, blank line above and below)
```

### Recommended Article Template

```
## 📮 AI 每日资讯 — 2025/xx/xx

> [关键词自然嵌入]引导语，概括今天内容

---

▎栏目一标题

段落内容，每行不超过50字，长内容手动换行。

▸ 要点说明：
  · 子项1
  · 子项2
  · 子项3

▸ 命令示例：
  claude mcp add sqlite -- npx ...
  --flag value

---

▎栏目二标题

（同上结构）

---

▎快讯

  · xxx
  · xxx

---

[关键词]提醒您：每天进步一点点 🦾
```

### Length Guidelines
- **Title field:** ≤ 50 chars (DingTalk truncates after this)
- **Body:** 1,500–2,500 chars (about 5-10 min read)
- Keep lines under 50 characters, manually wrap long sentences

### 📱 Mobile-Reading Optimization (手机阅读优化)

When the user reads on a phone (not desktop), add these specific formatting rules to the cron job prompt:

**Paragraphs:**
- Keep each paragraph to 3-4 short lines max — longer paragraphs scroll off-screen and users lose context
- Insert a blank line between every paragraph block
- Every line should be under ~40 Chinese characters (about 50 English chars)

**Headers & Spacing:**
- `##` for the main title is visible; `▎` as sub-headers are compact enough for mobile
- Leave 1 blank line above and below `---` separators
- `---` separators help users reorient after scrolling

**Lists on mobile:**
- Keep list items to 1-2 lines each
- Don't nest more than 2 levels deep (3+ levels are unreadable on narrow screens)
- Use `  ·` (2-space indent + dot) for list items — renders cleanly on DingTalk mobile

**No code blocks on mobile:**
- Commands should be described in natural language, not wrapped in ` ``` `
- If a command must be shown, indent 2 spaces and keep it under 40 chars per line
- Break long commands across lines with continuation `\`

**Inverted pyramid (key conclusion first):**
- Mobile readers scan — put the key takeaway as the FIRST sentence of each section
- Follow with supporting details only after the core message is delivered
- Wrong: "大模型评测涉及多个维度包括知识、推理、代码等方面，所以不能只看一个分数"
- Right: "不能只看一个分数。大模型评测要从知识、推理、代码等多个维度综合判断。"

**Emoji usage:**
- Emoji at section start (`▎📮`, `▎🔧`) helps visual scanning on a narrow screen
- Use consistently — if you put an emoji on one section header, put one on all of them

**Example of mobile-friendly layout vs bad layout:**
```
✅ GOOD (mobile):
▎大模型评测是干什么的

简单说，评测就是给模型考试。
和人类考试不一样，大模型的能力
是多维的——它既要会回答问题，
又要会写代码、会推理。

▸ 评测维度包括：
  · 知识能力 — 常识和专业
  · 推理能力 — 数学和逻辑
  · 代码能力 — 编写程序

❌ BAD (mobile):
▎大模型评测是干什么的

简单说，评测就是给模型"考试"。但和人类考试不一样，大模型的能力是多维的——它既要会回答问题，又要会写代码、会推理、会遵循指令、还要够安全不乱说话。所以评测不是跑一个分数就完事，而是从多个维度打分。

▸ 评测维度包括：知识能力（常识和专业）、推理能力（数学和逻辑）、代码能力（编写程序）、中文能力、安全与对齐
```

### Template File
A reusable daily-article template is available at `templates/daily-article-template.md` in this skill directory. Reference it from your cron job prompt for consistent formatting.

## Cron Job Self-Delivery Pattern

Since DingTalk is not a built-in Hermes delivery target, use this pattern in a cron job prompt:

**See also:** `references/dingtalk-cron-job-workflow.md` — step-by-step user-facing workflow for setting up DingTalk automated push cron jobs, including the "test first, deploy later" pattern users prefer.

### Pre-Deployment Testing (MANDATORY)

**Before creating the cron job**, test the webhook and keyword with a simple curl:

```bash
# Test webhook with keyword
curl -X POST "https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"msgtype":"text","text":{"content":"YOUR_KEYWORD 测试推送"}}'

# Expected success: {"errcode":0,"errmsg":"ok"}
# Expected keyword error: {"errcode":310000,"errmsg":"关键词不匹配"}
```

**If you get keyword mismatch:**
1. Check DingTalk robot settings → Security → Custom Keywords
2. Verify the exact keyword(s) configured (case-sensitive)
3. Update your test message to include the exact keyword
4. Try again until you get `{"errcode":0,"errmsg":"ok"}`
5. Only then proceed to create the cron job with the verified keyword

**Common issues:**
- Wrong webhook token (URL copied incorrectly)
- Keyword changed in DingTalk but not updated in config
- Multiple keywords configured but message contains none of them
- Keyword has special characters or spaces

**User workflow preference:**
Users typically want to see a test push before confirming deployment. When asked to set up a DingTalk cron job, the standard sequence is:
1. Get webhook URL and keyword from user
2. Test webhook with simple curl to verify
3. If success → create cron job
4. Run cron job once manually to verify full content delivery
5. Show user the result and ask for confirmation
6. If confirmed → job is set; if issues → debug and retry

### The Pattern

1. Agent generates content (using Hacker News API + browser navigation for freshness)
2. Agent uses `write_file` to create a JSON temp file:
   ```
   /tmp/dingtalk_daily.json
   ```
   Format:
   ```json
   {
     "msgtype": "markdown",
     "markdown": {
       "title": "📮 AI 每日资讯",
       "text": "markdown content with \\n for line breaks"
     }
   }
   ```

   **Practical tip — lenient JSON with real newlines:**
   When writing the JSON payload via `write_file`, you can use real
   newlines in the `"text"` value instead of escaping them with `\n`.
   DingTalk's JSON parser is lenient and accepts real newlines in
   string values. This makes the write_file content much more readable
   and easier to author. Example:

   ```json
   {
     "msgtype": "markdown",
     "markdown": {
       "title": "📮 ACP备考·Day 1",
       "text": "## 📮 ACP备考·Day 1 主题\n\n正文段落\n每行手动换行\n保持50字以内"
     }
   }
   ```

   This is not standard JSON (per RFC 8259), but DingTalk's API
   parser accepts it, so it works reliably with the `-d @file` curl
   pattern. Use this approach for readability; only resort to `\\n`
   escaping if the API rejects real newlines.

   **IMPORTANT: Validate JSON before curling.** The `write_file` tool's
   JSON linter may flag errors but the file IS written regardless — the
   content can be invalid JSON. Always validate before sending:

   ```bash
   # Using the correct Python path (NOT python3 — see Pitfall #15)
   /d/software/anaconda/python.exe -c "import json; json.load(open('/tmp/dingtalk_daily.json')); print('OK')"
   ```

   If validation fails, regenerate the JSON using the reliable pattern
   described in "Windows Temp Path" section (write .py script, execute
   with correct Python). Do NOT curl an invalid JSON — DingTalk returns
   `errcode: 40035 "缺少参数 json"`.
3. Agent validates JSON with the correct Python (see Pitfall #15), then uses `terminal` to curl POST:
   ```bash
   curl -s -X POST "WEBHOOK_URL" \
     -H "Content-Type: application/json" \
     -d @/tmp/dingtalk_daily.json
   ```
4. Verify response: `{"errcode":0,"errmsg":"ok"}`

### Key Prompt Instructions to Include

```markdown
## 推送方式
1. 先 write_file 写 /tmp/dingtalk_daily.json
2. 再 curl POST 到钉钉 webhook
3. 验证返回 {"errcode":0,"errmsg":"ok"}
```

Also include the keyword requirement and formatting rules from this skill.

### Cron Job Prompt Template

A well-structured daily-digest prompt includes:

```markdown
Generate a Chinese markdown article (~1500-2500 words, ~5 min reading) about [TOPIC].
Push it to DingTalk via webhook.

**Requirements:**\n- Must include keyword "KEYWORD" in the message body\n- Use the Hacker News API + browser navigation to find fresh content\n- Structure: practical tips + principle explanation + open-source recommendation + news\n- **DingTalk formatting rules:** No tables, no language specifiers on code blocks, use ▎ for section headings

**Delivery method:**
1. write_file /tmp/dingtalk_daily.json with the JSON payload
2. curl -s -X POST "<webhook_url>" -H "Content-Type: application/json" -d @/tmp/dingtalk_daily.json
3. Verify {"errcode":0,"errmsg":"ok"}
```

For recurring digests, explicitly tell the agent: "do not repeat previous days' content — use the Hacker News API + browser navigation to find fresh material."

### Daily Uniqueness for Recurring Jobs

When running a recurring daily cron job, the agent has no memory of what it pushed yesterday. To avoid repetition, the cron prompt MUST include explicit instructions:

- "Use the Hacker News API or browser navigation to find fresh content from today"
- "If nothing new is available, pick a subtopic you haven't covered before rather than repeating"
- Consider including a `current_day` tracker in the prompt with a topic list to rotate through

## Scheduling

Create a daily cron job:
```bash
hermes cron create \
  --name "dingtalk-daily" \
  --prompt "..." \
  --schedule "30 8 * * *" \
  --deliver local
```
--deliver local
```

### Educational Series (Multi-Week Content)

For daily push series that span multiple weeks (e.g., certification exam prep or learning a topic from scratch), use the topic planning template at `references/educational-series-topic-planning.md`.

**8-Week Standard Pattern** (60 days for certification prep):
- Weeks 1-2: Core foundations (basic concepts, syntax)
- Weeks 3-4: Major components (engine-specific deep dives)
- Week 5: Third major component
- Week 6: Practical/toolchain topics
- Week 7: Cross-cutting concepts (architecture, governance, best practices)
- Week 8: Final review + mock exams (Days 50-60: intensive practice tests)

**Daily Content Structure** (must follow):
```
▎核心概念
▎🔥 高频考点 & 避坑指南
▎实战场景
▎⚡️ 每日一练（4选1题目+答案解析）
```

**Progression Rules**:
- Each day covers ONE concept in depth (not 3-5 shallow items)
- Include "Day X" in title for progress tracking
- Week checkpoints (Day 7, 14, 21, 28, 35, 42, 49) must be tests, not new content
- Final week (Days 50-60) should be 100% practice tests
- Mock exam answers published in NEXT day's push, not same-day

**Example**: See `references/aliyun-acp-study-plan.md` for a complete 60-day ACP Big Data Engineer certification study plan with 200+ practice questions.

**Research tips**: See `references/aliyun-acp-content-research.md` for strategies to research Aliyun-specific product topics when docs are JS-rendered and hard to scrape. Covers working URL patterns, curl extraction, and DingTalk-safe SQL formatting.

### ⚠️ Gateway Dependency

The Hermes cron scheduler **runs inside the Gateway process**. Cron jobs will NOT fire automatically unless the Gateway is running:

```bash
hermes cron status        # Check if scheduler is active
                          # If it says "Gateway is not running — cron jobs will NOT fire":
hermes gateway            # Run in foreground (stays running in terminal)
hermes gateway install    # Install as background service (persistent)
```

**Gateway Already Running?**
If you get `❌ Gateway already running (PID XXXXX)` when trying to start it:
```bash
hermes gateway stop       # Stop existing gateway first
hermes gateway            # Then start new one
# OR
hermes gateway restart    # Replace existing gateway with new one
```

**On Windows with Gateway install:**
`hermes gateway install` asks 3 questions:
1. "Start the gateway now after install?" → answer Y
2. "Start automatically on Windows login with a Scheduled Task?" → answer Y (for auto-start on boot)
3. "Open the UAC prompt now?" → answer y (prompts a Windows UAC dialog the user must approve)

The UAC dialog is needed to create the Scheduled Task. The user must click **Yes** on the dialog for it to complete.

### Windows Temp Path for Cron Job Self-Delivery

On Windows (git-bash), `/tmp/` exists and maps to `C:\Users\<user>\AppData\Local\Temp\`. The `write_file` tool can write to `/tmp/` paths and the `terminal` tool can read them — this is the standard pipeline.

However, the `execute_code` sandbox does NOT have access to `/tmp/` — it uses a sandbox-specific temp directory under `~/AppData/Local/Temp/hermes_sandbox_*/` and cannot read files written by `write_file` or `terminal` to `/tmp/`.

### Reliable JSON Generation Workflow (Windows)

Writing JSON with complex Chinese text directly via `write_file` can produce invalid JSON (the file IS written but JSON linter may flag errors). For reliable JSON generation:

1. **Write a Python script** to `C:\Users\<user>\AppData\Local\Temp\gen_json.py` using `write_file` — build the JSON in Python code, then `json.dump()` with `ensure_ascii=False`
2. **Execute it with the correct Python** path — NOT `python3` (see Pitfall #15)
3. **Curl with the resulting JSON** from `/tmp/dingtalk_daily.json` (the script writes to the shared temp path)

Example script content:
```python
import json
text = "markdown content\nwith line breaks"
data = {"msgtype": "markdown", "markdown": {"title": "...", "text": text}}
with open(r"C:\Users\<user>\AppData\Local\Temp\dingtalk_daily.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
```

Then:
```bash
# Use the correct Python (NOT python3)
/d/software/anaconda/python.exe C:\Users\<user>\AppData\Local\Temp\gen_json.py

# Then curl as usual
curl -s -X POST "WEBHOOK" -H "Content-Type: application/json" \
  -d @/c/Users/<user>/AppData/Local/Temp/dingtalk_daily.json
```

**For cron job self-delivery (write_file + curl):**
- The `write_file` tool CAN write to `/tmp/` paths (it works regardless of the sandbox)
- The `terminal` tool (running git-bash) CAN read from `/tmp/` paths
- So `/tmp/dingtalk_daily.json` is the safe canonical path
- Alternative: use `$TEMP/dingtalk_daily.json` on Windows, but `/tmp/` is simpler and portable

**The pattern in the cron job prompt:**
The write_file + curl pipeline works best with consistent paths. Always specify the path explicitly in both the write_file and the curl command.

Without the Gateway, the job still exists in `jobs.json` but no scheduler tick will execute it. This is the #1 reason users think their cron jobs "aren't working" — the job config is correct, but the process isn't alive to drive it.

## Content Research (No `web_search` tool exists)

There is **no `web_search` tool** available in Hermes. The skill references that say "use web_search" are stale. Use these working alternatives instead:

### Primary: Hacker News API (fast, reliable, no bot detection)

Fetch today's top AI-related stories via the HN Firebase API:

```bash
# Get top story IDs
curl -s "https://hacker-news.firebaseio.com/v0/topstories.json"

# Get individual story details (replace ID)
curl -s "https://hacker-news.firebaseio.com/v0/item/48736605.json"
```

Each story item returns: `title`, `url`, `score`, `descendants` (comment count), `by` (author), `time` (Unix timestamp). Use `browser_navigate` on the `url` field for full article content.

This is the fastest, most reliable source for fresh tech/AI news. The Firebase API has no rate limits and returns clean JSON.

### Secondary: Browser navigation to news sites

Use `browser_navigate` to reach:
- `https://news.ycombinator.com/` — real-time top stories with titles, scores, and comment counts visible in the accessibility tree
- `https://www.anthropic.com/news` — Anthropic product releases
- `https://mistral.ai/news/` — Mistral releases
- `https://deepmind.google/discover/blog/` — DeepMind updates

### When HN has nothing relevant

For highly specific topics (e.g., "latest RAG techniques", "new MCP servers"), use `browser_navigate` + `browser_console(expression=...)` to search Google programmatically, or navigate directly to known content aggregators.

## Content Generation Strategy

For daily AI/tech content delivery, structure articles as a **5-minute read** (1,500–2,500 chars).

### Topic Pool (pick 2-3 per day)

1. **Claude Code tips** — concrete usage: MCP config, CLAUDE.md rules, print mode (`-p`), custom subagents, `--allowedTools`, hooks
2. **AI Agent principles** — MCP protocol, ReAct pattern, Function Calling, Tool Use design, agent orchestration
3. **Open-source project spotlight** — one AI/LLM project: what problem it solves, quick-start, why it matters
4. **AI concept explained** — plain-language explainer: Transformer attention, RAG, embeddings, context window management, prompt engineering internals
5. **Industry news** — model releases, framework updates, paper summaries

### Uniqueness Rule

Every day MUST be different. Use the Hacker News API (see above) to find fresh content. If nothing new surfaces, dive deeper on an existing topic rather than repeating the same tips.

### Keyword Embedding

If the DingTalk robot requires a custom keyword, embed it naturally in the opening quote or closing sign-off line — e.g., `钢铁侠提醒您：每天进步一点点 🦾`. The title field is NOT checked for keywords; only the `text` body is scanned.

### No Keyword Configured?

If the robot has no keyword configured, it runs unrestricted. You can switch security methods later in DingTalk robot settings without recreating the robot — just go to Group Settings → Smart Group Assistant → robot settings → Security.

### Recommended Section Structure

```markdown
1. 🔧 Hands-on tip (e.g., Claude Code feature walkthrough)
2. 🤖 Concept explainer (e.g., ReAct, MCP, RAG)
3. ⭐ Open-source recommendation (project + quick start)
4. 📡 Quick news (3-4 bullet items)
```

## Alternative Delivery: PushPlus (WeChat)

When the user wants to receive articles on WeChat instead of DingTalk, use **PushPlus** (pushplus.plus). See `references/pushplus-alternative.md` for full setup.

The cron job pattern is identical to DingTalk self-delivery, just the webhook URL changes:

```bash
curl -X POST "https://www.pushplus.plus/send" \
  -H "Content-Type: application/json" \
  -d @/tmp/pushplus_daily.json
```

PushPlus user tokens are permanent — they do not expire. Free tier allows 200 messages/day.

## Cron Job Persistence

Cron job configurations are stored in a plain JSON file:

```
~/AppData/Local/hermes/cron/jobs.json
```

Each job has: `id`, `name`, `prompt`, `schedule`, `repeat`, `enabled`, `state`, `next_run_at`. Logs from past runs go in:

```
~/AppData/Local/hermes/cron/output/
```

The scheduler is a lightweight user-space process that scans `jobs.json` every ~15 seconds. There is no OS-level cron dependency.

Manage with `hermes cron list|status|run|pause|resume|remove|edit`.

Use `hermes cron status` first when diagnosing a non-firing job — it tells you if the Gateway/scheduler is even alive, which is the most common root cause.

## Verification

- **Webhook:** Response must be `{"errcode":0,"errmsg":"ok"}`
- **Keyword error:** `{"errcode":310000,"errmsg":"关键词不匹配"}` — add the keyword into the message body
- **Missing JSON:** `{"errcode":40035,"errmsg":"缺少参数 json"}` — JSON is malformed; write to file and use `-d @file` instead of inline
- **Signature error (加签):** Compute HMAC-SHA256 with timestamp + secret, append `&timestamp=...&sign=...` to the URL

**See also:** `references/dingtalk-webhook-error-codes.md` — comprehensive error code reference with debugging workflows for all common DingTalk webhook failures.

## Pitfalls

1. **Gateway already running conflict** — When starting `hermes gateway`, if you get `❌ Gateway already running (PID XXXXX)`, the existing process must be stopped first. Use `hermes gateway restart` to replace it, or `hermes gateway stop` then `hermes gateway`. Multiple gateway processes cause port conflicts and cron scheduling issues.
2. **Webhook keyword verification failure (errcode 310000)** — Before creating a cron job, always test the webhook with a simple curl using the exact keyword configured in DingTalk. If the test fails, the cron job will also fail silently. Common causes: wrong token, keyword mismatch (case-sensitive), keyword changed in DingTalk settings, or multiple keywords where message contains none. Fix: verify DingTalk robot settings → Security → Custom Keywords, test until `{"errcode":0,"errmsg":"ok"}`, then proceed.
3. **JSON escaping in write_file** — DingTalk webhook expects clean JSON. Use write_file tool (not terminal echo heredoc) to avoid shell interpolation issues.
4. **Windows curl caveats** — On git-bash, `-d @file` works fine; avoid inline `-d '{...}'` with complex markdown since shell quoting is unreliable.
5. **Keyword requirement** — If the robot is configured with custom keywords, EVERY message must contain at least one keyword. Missing keyword = silent failure (errcode 310000).
6. **Title is not checked for keywords** — DingTalk only scans the `text` field for keywords, not the `title`.
7. **Markdown not HTML** — DingTalk strips all HTML. Do not use `<br>`, `<div>`, `<img>`, or any tags.
8. **Cron job won't fire — Gateway not running** — The most common cause of "job not working". The cron scheduler lives inside the Gateway process. Check with `hermes cron status`. If it reports "Gateway is not running", start the Gateway.
9. **URL quoting in cron job prompts** — The curl command inside a cron job's prompt must have the URL properly quoted. Wrong: `"https://...?access_token=TOKEN -H"` (no closing quote before `-H`). Correct: `"https://...?access_token=TOKEN" -H`. Without the closing quote, bash treats the entire `-H "Content-Type: ..."` as part of the URL argument.
10. **Python urllib on Windows** — `urllib.request.urlopen` with HTTPS may fail with exit code 49 on git-bash. Use curl with a file payload (`-d @file`) instead of Python's `urllib` for sending to DingTalk.
15. **`python3` on Windows points to a broken WindowsApps stub** — On this Windows host, `which python3` resolves to the Microsoft Store Python stub under `AppData/Local/Microsoft/WindowsApps/` which fails with exit code 49 on most commands. The real Python is at `/d/software/anaconda/python.exe` (or discoverable via `which python` which returns the Anaconda path). Always verify the Python path before using it for JSON generation or script execution. Use this pattern:
    ```bash
    # Check valid Python
    which python           # /d/software/anaconda/python ← correct
    python --version       # Python 3.12.4
    /d/software/anaconda/python.exe --version  # explicit path
    ```
    Do NOT rely on `python3` — it will produce exit code 49 without useful error output.
12. **Sequential topic plans need a full list in the prompt** — Cron agents have no memory of previous days. To avoid repetition, include the entire multi-week topic list in the cron prompt and tell the agent to pick sequentially. See `references/educational-series-topic-planning.md` and `references/topic-plan-sequences.md`.
13. **Aliyun docs are JS-rendered SPAs — deep URLs may genuinely 404** — `browser_navigate` to deep Aliyun help doc URLs (e.g., `/zh/maxcompute/user-guide/sql-overview`, `/zh/maxcompute/user-guide/create-sql-job`) often returns a real HTTP 404 page, not just a rendering artifact. The page title confirms "404错误页" — these sub-page URLs genuinely do not exist as standalone document pages. Always navigate to product root pages (e.g., `/zh/maxcompute/`) and use the left-side menu tree to find specific docs — clicking items in the TOC triggers the SPA router correctly. See `references/aliyun-acp-content-research.md` for working URL patterns and fallback strategies.
14. **SQL code blocks in DingTalk** — Always use plain backticks or indented 2-space blocks for SQL examples. Never use language-annotated fenced blocks (```sql). Keep each line under 40 Chinese characters. Break long SQL statements across multiple lines.
