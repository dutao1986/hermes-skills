# DingTalk Cron Job Setup Workflow

Standard user-facing workflow for setting up DingTalk automated push cron jobs.

## User Preference: Test First, Deploy Later

Users typically want to:
1. See a test push before confirming deployment
2. Verify the webhook and keyword work correctly
3. See a sample of the actual content that will be pushed
4. Only then approve the automated cron job

## Step-by-Step Workflow

### Phase 1: Information Gathering

```
Agent: "I need the following to set up DingTalk automated push:
       1. DingTalk webhook URL (with access_token)
       2. Required keyword(s) configured in DingTalk robot security
       3. Push schedule (e.g., 'daily at 10:00 AM')
       4. Content topic/purpose (e.g., 'ACP exam prep', 'daily AI news')"

User: provides webhook URL, keyword, schedule, and topic
```

### Phase 2: Pre-Deployment Testing

```bash
# Test webhook with simple keyword test
curl -X POST "WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"msgtype":"text","text":{"content":"KEYWORD 测试推送"}}'
```

**If success (errcode: 0):**
- Proceed to Phase 3

**If keyword mismatch (errcode: 310000):**
- Ask user to verify keyword in DingTalk settings
- Test again with correct keyword
- Don't proceed until test passes

### Phase 3: Sample Content Generation

```
Agent: "Webhook verified. Now generating sample content..."
       [Uses delegate_task or generates content directly]
       "Here's a sample of what the daily push will look like:"
       [Shows formatted markdown preview]
       "Do you want to adjust the format, tone, or structure?"
```

**User responses:**
- "Good, proceed" → Go to Phase 4
- "Adjust X" → Modify content, show preview again, repeat
- "Too long/short" → Adjust length guidelines

### Phase 4: Push Sample to DingTalk

```bash
# Create JSON payload with full sample content
write_file /tmp/dingtalk_sample.json '{...}'

# Push to DingTalk
curl -X POST "WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d @/tmp/dingtalk_sample.json

# Verify response
# Expected: {"errcode":0,"errmsg":"ok"}
```

```
Agent: "Sample pushed to DingTalk. Check your group to see how it renders.
       Does it look good on your phone?"
```

**User responses:**
- "Looks good, set it up" → Go to Phase 5
- "Too small on mobile" → Adjust formatting, re-push
- "Keyword placement odd" → Move keyword to natural position

### Phase 5: Create Cron Job

```bash
# Create the cron job with verified settings
hermes cron create \
  --name "USER_FRIENDLY_NAME" \
  --prompt "FULL_PROMPT_WITH_KEYWORD_AND_FORMATTING_RULES" \
  --schedule "CRON_EXPRESSION" \
  --repeat NUMBER \
  --deliver local
```

```
Agent: "Cron job created:
       - Schedule: [TIME] daily
       - Repeat: [COUNT] times
       - Webhook: [VERIFIED]
       - Keyword: [VERIFIED]
       Starting Gateway now..."
```

### Phase 6: Start Gateway and Verify

```bash
# Check gateway status
hermes cron status

# If not running, start it
hermes gateway install  # or hermes gateway
```

```
Agent: "Gateway is running. The first scheduled push will be at [TIME].
       Want me to run it once now so you can verify the full automation?"
```

**User:**
- "Yes, run it now" → Manually execute with `hermes cron run JOB_ID`
- "No, wait for schedule" → Deployment complete

### Phase 7: Manual Test Run (Optional but Recommended)

```bash
# Run the job once to verify everything works end-to-end
hermes cron run JOB_ID

# Monitor output
tail -f ~/AppData/Local/hermes/cron/output/JOB_ID/latest.log
```

```
Agent: "Job ran successfully. Check DingTalk for the result.
       If all looks good, the automation is live and will run automatically at [TIME]."
```

## Common Deviations

### User Has Multiple Webhooks

If user provides multiple webhook URLs for different groups:
- Ask which one to use for this automation
- Consider creating multiple cron jobs if they want different content per group
- Document each webhook's purpose and keyword

### User Changes Mind Mid-Process

If user wants to adjust schedule or keyword after testing:
- Update the cron job: `hermes cron update JOB_ID --schedule "NEW_SCHEDULE"`
- Or remove and recreate if major changes needed
- Always re-test webhook after keyword changes

### Gateway Already Running

If `hermes gateway` fails with "already running":
```bash
hermes gateway restart  # Replace existing gateway
# OR
hermes gateway stop && hermes gateway  # Stop then start
```

## Checklist

Before marking a DingTalk cron job setup as complete:

- [ ] Webhook URL and keyword obtained from user
- [ ] Simple curl test with keyword passed (errcode: 0)
- [ ] Sample content generated and shown to user
- [ ] Sample pushed to DingTalk and user approved
- [ ] Cron job created with correct schedule
- [ ] Gateway started and `hermes cron status` shows active
- [ ] Optional: Manual test run executed successfully
- [ ] User confirmed ready for automation to go live

## Failure Recovery

If the user reports the cron job isn't pushing:

```bash
# 1. Check gateway status
hermes cron status

# 2. Check last run error
hermes cron list

# 3. If gateway not running, start it
hermes gateway restart

# 4. If keyword error, test webhook again (token may have changed)
curl -X POST "WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"msgtype":"text","text":{"content":"KEYWORD test"}}'

# 5. If webhook changed, update cron job
hermes cron update JOB_ID --prompt "NEW_PROMPT_WITH_NEW_WEBHOOK"
```

## Communication Style

- Be concise in agent responses
- Show concrete curl commands and responses
- Don't explain what you're going to do — just do it
- After testing, show the user the result (e.g., "errcode: 0, push successful")
- If something fails, show the exact error response and explain next step
- Never ask "should I test?" — just test proactively