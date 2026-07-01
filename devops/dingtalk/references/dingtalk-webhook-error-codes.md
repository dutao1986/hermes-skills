# DingTalk Webhook Error Codes

Common error responses when pushing to DingTalk webhooks and how to debug them.

## Success Response

```json
{"errcode":0,"errmsg":"ok"}
```

## Common Error Codes

### 310000 - 关键词不匹配 (Keyword Mismatch)

**Response:**
```json
{
  "errcode": 310000,
  "errmsg": "错误描述:关键词不匹配;解决方案:请联系群管理员查看此机器人的关键词，并在发送的信息中包含此关键词;"
}
```

**Cause:**
- The DingTalk robot is configured with custom keyword security
- Your message does NOT contain any of the configured keywords

**Debugging steps:**
1. Check DingTalk group settings → Smart Group Assistant → Robot settings → Security
2. Verify the exact keyword(s) configured (case-sensitive, watch for spaces)
3. Test with simple curl:
   ```bash
   curl -X POST "https://oapi.dingtalk.com/robot/send?access_token=TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"msgtype":"text","text":{"content":"KEYWORD 测试"}}'
   ```
4. If multiple keywords are set, your message must contain at least ONE of them
5. Remember: DingTalk only checks the `text` field, NOT the `title` field

**Common mistakes:**
- Wrong keyword case (e.g., "钢铁侠" vs "钢铁侠" with hidden characters)
- Keyword contains spaces you're not including
- Using the wrong webhook token (copied from a different robot)
- Robot settings changed but webhook URL in config wasn't updated

### 40035 - 缺少参数 json (Missing JSON Parameter)

**Response:**
```json
{
  "errcode": 40035,
  "errmsg": "缺少参数 json"
}
```

**Cause:**
- JSON payload is malformed or not properly formatted
- Using inline `-d '{...}'` with complex markdown that breaks shell quoting
- write_file created a file but the JSON content inside is invalid (common with complex Chinese text)

**Fix:**
- Use write_file to create the JSON file, then curl with `-d @file`:
  ```bash
  write_file /tmp/payload.json '{...}'
  curl -X POST "WEBHOOK_URL" -H "Content-Type: application/json" -d @/tmp/payload.json
  ```
- **Validate the JSON before curling** — write_file may create the file even if the JSON is invalid:
  ```bash
  # On Windows, use the correct Python path (python3 may be a broken stub)
  /d/software/anaconda/python.exe -c "import json; json.load(open('/tmp/payload.json')); print('OK')"
  ```
- If validation fails, the most reliable approach on Windows is to **write a Python script** that generates the JSON, then execute it with the correct Python (see "Windows Temp Path" section in the main SKILL.md for the full pattern)
- Avoid inline JSON in terminal commands for complex content

### 400 - Invalid Request

**Response:**
```json
{
  "errcode": 400,
  "errmsg": "错误描述:invalid request;"
}
```

**Cause:**
- Invalid JSON structure
- Missing required fields (`msgtype`, `text` or `markdown`)
- Content exceeds size limits

**Fix:**
- Verify JSON structure matches DingTalk API spec
- Check that `msgtype` is either "text" or "markdown"
- For markdown: ensure both `title` and `text` fields are present

### 401 - Invalid Token

**Response:**
```json
{
  "errcode": 401,
  "errmsg": "错误描述:token is not exist;"
}
```

**Cause:**
- Wrong or expired webhook token
- Robot deleted in DingTalk but token still being used

**Fix:**
- Verify webhook URL in DingTalk robot settings
- Recreate robot if deleted
- Check for typos in the access_token parameter

## Testing Workflow

Before deploying a cron job, ALWAYS test the webhook:

```bash
# Step 1: Test with minimal content + keyword
curl -X POST "https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"msgtype":"text","text":{"content":"KEYWORD 测试推送"}}'

# If errcode 0 → proceed to full content test
# If errcode 310000 → verify keyword in DingTalk settings

# Step 2: Test with actual content format
write_file /tmp/test-dingtalk.json << 'EOF'
{
  "msgtype": "markdown",
  "markdown": {
    "title": "测试标题",
    "text": "KEYWORD\n\n测试内容"
  }
}
EOF

curl -X POST "https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d @/tmp/test-dingtalk.json

# Step 3: Only after both tests pass, create the cron job
```

## Cron Job Debugging

If a cron job is failing silently:

```bash
# 1. Check if Gateway is running
hermes cron status

# 2. Check last run status
hermes cron list

# 3. Look at the job output
ls -lh ~/AppData/Local/hermes/cron/output/JOB_ID/
cat ~/AppData/Local/hermes/cron/output/JOB_ID/latest.md

# 4. Manually run the job to see real-time errors
hermes cron run JOB_ID
```

Common cron job failures:
- Gateway not running (scheduler never ticks)
- Webhook token wrong in prompt (errcode 401)
- Keyword mismatch in generated content (errcode 310000)
- JSON malformed in generated content (errcode 40035)
- Content too long (DingTalk truncates or rejects)