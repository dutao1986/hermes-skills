# Feishu / Lark Cookie Injection

## Domains to cover
Each cookie needs **two entries** — root domain and tenant-specific subdomain:

| Domain | Scope |
|---|---|
| `.feishu.cn` | Root — covers all Feishu pages |
| `lcna31l6eggn.feishu.cn` | Tenant-specific — covers this workspace |

## Key cookies for Feishu auth
These are the essential session cookies (others are analytics/tracking and optional):

| Cookie | Purpose |
|---|---|
| `session` | Main session token (base64-encoded) |
| `session_list` | Session token history |
| `passport_app_access_token` | JWT access token |
| `sl_session` | Signed session with user/tenant info |
| `passport_web_did` | Web device ID |
| `_csrf_token` | CSRF protection |
| `s_v_web_id` | Bot detection fingerprint |
| `locale` / `i18n_locale` | Language setting (`zh-CN`) |
| `t_beda37` | Unknown, but needed |

## Validation
After injection, navigate to the target wiki page. If it loads without redirecting to `accounts.feishu.cn/accounts/page/login`, cookies worked.

## Troubleshooting
- **Still redirects to login**: Cookies expired (Feishu sessions expire after ~24h). Ask user to export fresh cookies.
- **403 / 4401 errors**: Missing `query_scope=all` or `app_id=2` URL params, or session cookie invalid.
- **Partial content loads**: Additional cookies needed — compare what's in camofox vs the user's browser.
