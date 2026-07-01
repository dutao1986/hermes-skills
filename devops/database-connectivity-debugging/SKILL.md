---
name: database-connectivity-debugging
description: "Systematic debugging workflow for database connection failures — network, port, auth, config, JDBC/DSN parameters."
---

# Database Connectivity Debugging

Systematic approach when a user says "I can't connect to [database]."

## Priority (most common causes first)

1. Network reachability
2. Port open / firewall
3. DB service running
4. User remote access permission
5. Authentication plugin incompatibility
6. Connection string / JDBC URL parameters
7. SSL/TLS mismatch

## Step-by-Step Workflow

### 1. Network Check (ping)

```bash
ping <host>          # Windows
ping -c 4 <host>     # Linux/Mac
```

→ Timeout or packet loss = network issue (different subnet, VPN needed).

### 2. Port Check (telnet/curl)

```bash
telnet <host> <port>
curl -v telnet://<host>:<port> --connect-timeout 5
```

→ Connection refused = firewall blocking OR DB only listening on localhost.
→ Connection established but no data = port open but not MySQL/PostgreSQL protocol.
→ If a MySQL handshake packet comes back, note the **version** and **auth plugin**.

**Key insight**: MySQL 8.x returns `caching_sha2_password` as auth plugin in the handshake. This is a common source of JDBC failures with old drivers.

### 3. Test Actual Authentication

Install `pymysql` or `psycopg2` and try connecting:

```python
import pymysql
try:
    conn = pymysql.connect(
        host='<host>', port=3306,
        user='root', password='***',
        connect_timeout=5
    )
    cur = conn.cursor()
    cur.execute("SELECT user, host FROM mysql.user WHERE user='root'")
    for row in cur.fetchall():
        print(f"  {row[0]}@{row[1]}")
except Exception as e:
    print(f"Auth failed: {e}")
```

→ If connection succeeds, check `root@%` exists. If only `root@localhost` exists, the user lacks remote access.
→ Run a quick `SELECT` from an actual table to confirm data access.

### 4. JDBC / Connection String Parameters (MySQL 8.x)

If network/port/auth all pass but JDBC from an application still fails:

**Wrong:**
```
jdbc:mysql://host:3306
```

**Right (MySQL 8.x, caching_sha2_password):**
```
jdbc:mysql://host:3306?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Shanghai
```

| Parameter | Why |
|-----------|-----|
| `useSSL=false` | MySQL 8.x defaults to SSL; no cert configured = handshake fail |
| `allowPublicKeyRetrieval=true` | `caching_sha2_password` needs server public key for password encryption |
| `serverTimezone=Asia/Shanghai` | Driver/server timezone mismatch causes datetime errors |

Also check `mysql-connector-java` version ≥ 8.0.x (5.x drivers don't support `caching_sha2_password`).

### 5. For PostgreSQL

```
jdbc:postgresql://host:5432/db?sslmode=disable
```

Common issues: `pg_hba.conf` restricts by IP range, or `listen_addresses` doesn't include `'*'`.

### 6. For SQLite

SQLite is file-based — no network. Check file path and write permissions.

## Key Discovery: MySQL 8.4.x Handshake

MySQL 8.4.x (e.g. 8.4.9) uses `caching_sha2_password` by default. The handshake packet reveals the version and auth plugin:

```
MySQL 版本: 8.4.9
认证插件: caching_sha2_password
```

This alone tells you the JDBC URL needs the extra parameters (step 4).

## Pitfalls

- **Ping succeeds but port fails**: Firewall allow ping but block port. Still a network issue.
- **Telnet connects but MySQL client fails**: Could be auth plugin mismatch (mysql_native_password vs caching_sha2_password).
- **Docker environment**: The terminal may be running in a Docker container with a different network namespace than the user's actual application. `172.18.0.x` IPs are Docker internal — the user's app runs on the host network. Test from both.
- **Dual home networks**: VPNs create virtual adapters that may supersede LAN routes. Check `tracert` or `route print`.
- **Root default config**: On fresh MySQL installs, `root@localhost` uses `auth_socket` plugin (Linux) — password-based auth from remote fails even if user exists.
