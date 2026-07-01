---
name: internal-api-automation
description: "Automate internal company platform operations via REST API — create/manage scheduled tasks, generate code, and wire up API calls programmatically."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [api, automation, scheduled-tasks, internal-platform, devops]
    related_skills: [cronjob, writing-plans]
---

# Internal Platform API Automation

Automate interactions with your company's internal platform — creating scheduled tasks, writing code into them, and configuring API calls — all through its REST API instead of manual browser operation.

## When to Use

- User says "帮我创建一个定时任务…" or describes a recurring manual task creation flow
- The internal platform exposes REST APIs for CRUD operations on tasks/jobs/workflows
- The pattern is: generate code → call platform API to create task → verify → done

## Workflow

### Step 1: Get API Details from the User

Before anything can be automated, collect:

```
- Base URL (e.g. https://api.company.com)
- Auth mechanism (Token, API Key, Cookie, OAuth)
- API endpoint(s) for creating/updating scheduled tasks
- Payload schema (what fields: task name, cron expression, code content, etc.)
```

If the user doesn't know the API details, ask them to check internal documentation or provide a HAR/network trace from the browser devtools while they create a task manually.

### Step 2: Test Authentication

Always test auth first:

```python
import requests
resp = requests.get(
    f"{base_url}/api/v1/tasks",
    headers={"Authorization": f"Bearer {token}"}
)
resp.raise_for_status()
```

If auth fails, do NOT proceed — ask the user for correct credentials.

### Step 3: Generate Code Based on the User's Description

The user describes what the task should do in natural language. Generate the appropriate code (Python is the default unless specified otherwise):

- **Data collection tasks** → script that calls an API, processes response, writes to DB/file
- **Cleanup tasks** → script that deletes stale data, archives logs
- **Report generation** → script that queries data and outputs a formatted report
- **Monitoring/alerting** → script that checks conditions and sends notifications

Key rules for generated code:
- Include proper error handling (try/except with logging)
- Add a `main()` function with `if __name__ == "__main__":` guard
- Add comment headers with task name and description
- Include reasonable timeouts for HTTP calls
- Never hardcode secrets — use env vars or the platform's built-in secret management

### Step 4: Create the Scheduled Task via API

Construct the API request with the generated code and task metadata:

```python
payload = {
    "name": task_name,
    "description": description,
    "cron": cron_expression,       # e.g. "0 8 * * *"
    "code": generated_code,
    "language": "python",
    "enabled": True,
    # ... any other platform-specific fields
}
resp = requests.post(f"{base_url}/api/v1/tasks", json=payload, headers=auth_headers)
resp.raise_for_status()
task_id = resp.json().get("id")
```

### Step 5: Verify the Task Was Created

Confirm the task exists and is enabled:

```python
resp = requests.get(f"{base_url}/api/v1/tasks/{task_id}", headers=auth_headers)
```

Report to the user:
- Task name
- Cron schedule (in human-readable form)
- Task ID
- Status (enabled/disabled)
- A reminder that the task will trigger on its next scheduled time

## Pitfalls

- **Token expiry**: Long-lived scheduled tasks may need tokens that don't expire. Check if the platform supports service accounts or API tokens with no TTL.
- **Code length limits**: Some platforms cap the code field (e.g. 64KB). If the generated code exceeds it, split into multiple tasks or reference an external script.
- **Cron syntax**: Confirm whether the platform uses standard 5-field cron or a different format (6-field with seconds, or a custom DSL).
- **Idempotency**: If the user wants to "update" an existing task, use the UPDATE endpoint, not CREATE — otherwise they'll get duplicate tasks.
- **Rate limiting**: Internal platforms often have per-user rate limits. Space out creates if the user wants to batch-create many tasks.
- **Code validation**: Some platforms validate code server-side before accepting it. If the create fails with a validation error, adjust the code (e.g. non-Python-3-only syntax, missing imports).

## References

See `references/api-integration-patterns.md` for session-specific API schemas and auth patterns used in past integrations.
