---
name: gitee
description: Authenticate, manage, and automate Gitee.com repositories — SSH setup, Personal Access Token, API operations (list, create, delete repos), and Git remote management.
tags: [gitee, git, api, china, code-hosting, authentication]
platforms: [linux, macos, windows]
---

# Gitee

Gitee (gitee.com) is a Chinese code hosting platform similar to GitHub. This skill covers SSH and API integration for Hermes.

## Authentication

Gitee has two separate auth mechanisms:

### 1. SSH Key (Git operations only)

SSH keys handle `git clone`, `git push`, `git pull` — **not API operations**.

**Test SSH connection:**
```bash
ssh -T git@gitee.com
# Expected: "Hi <username>(@<username>)! You've successfully authenticated..."
```

**Accept host key on first connection:**
```bash
ssh-keyscan -H gitee.com >> ~/.ssh/known_hosts
```

**Important:** SSH keys CANNOT delete repos, create issues, manage PRs, or do anything through the REST API. They only authorize Git transport.

### 2. Personal Access Token (API operations)

Required for all REST API calls. Create one at:
https://gitee.com/profile/personal_access_tokens

**Scopes to grant by operations needed:**
- `projects` — create, delete, rename repos
- `issues` — create/manage issues
- `pull_requests` — create/manage PRs
- `notes` — comments

**Store in `.env`:**
```
GITEE_TOKEN=<your-token>
```

**Verify token:**
```bash
curl -s "https://gitee.com/api/v5/user?access_token=$GITEE_TOKEN"
```

## Common API Operations

Base URL: `https://gitee.com/api/v5`

### List user repos
```bash
curl -s "https://gitee.com/api/v5/users/<username>/repos?access_token=$GITEE_TOKEN&per_page=50"
```

### Get repo details
```bash
curl -s "https://gitee.com/api/v5/repos/<owner>/<repo>?access_token=$GITEE_TOKEN"
```

### Delete a repo
```bash
curl -X DELETE "https://gitee.com/api/v5/repos/<owner>/<repo>?access_token=$GITEE_TOKEN"
```
Returns `204 No Content` on success, `404` if the repo doesn't exist.

### Create a repo
```bash
curl -X POST "https://gitee.com/api/v5/user/repos?access_token=$GITEE_TOKEN" \
  -d "name=<repo-name>" \
  -d "description=<description>" \
  -d "private=false"
```

### Check user info
```bash
curl -s "https://gitee.com/api/v5/users/<username>?access_token=$GITEE_TOKEN"
```

### Check org repos (if repo belongs to an org)
```bash
curl -s "https://gitee.com/api/v5/orgs/<org>/repos?access_token=$GITEE_TOKEN&per_page=50"
```

## Git Remote Management

### Add Gitee as a remote to an existing local repo
```bash
git remote add gitee git@gitee.com:<username>/<repo>.git
git push gitee main
```

### Clone a Gitee repo
```bash
git clone git@gitee.com:<username>/<repo>.git
```

## Troubleshooting

### Host key verification failed
Run `ssh-keyscan -H gitee.com >> ~/.ssh/known_hosts` first.

### 404 on repo operations
- Check if the repo name is correct (case-sensitive)
- Check if the repo belongs to an organization, not the user
- The repo may have been deleted already

### API returns "Not Found Project" for a repo that exists
The repo might belong to an organization. Check with the org listing endpoint above.

### Token permissions insufficient
If an API call succeeds but returns partial data, the token may lack the required scope. Recreate the token at https://gitee.com/profile/personal_access_tokens with broader scopes.

## Pitfalls

- **SSH key ≠ API token.** Users often assume SSH auth covers everything. It does not. Always explain the two-auth distinction explicitly when setting up Gitee.
- **`setx PATH` on Windows truncates at 1024 chars.** Use `[Environment]::SetEnvironmentVariable` via PowerShell instead.
- **Token stored in `.env` is plaintext.** Treat it like a password.
- **Gitee API returns `{"message":"Not Found Project"}` (HTTP 404) not just for missing repos but also if the token doesn't have permission to see the repo.** Check token scopes before concluding the repo was deleted.
- **Gitee uses `master` as default branch** (not `main` like GitHub). When pushing, be explicit: `git push gitee master` or `git push gitee main:master`.
