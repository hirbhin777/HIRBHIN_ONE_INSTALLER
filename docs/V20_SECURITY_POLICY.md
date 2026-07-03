# HIRBHIN COMMAND CENTER OS V20 — Security Policy

## Core Principles

1. **Local-only by default** — API binds to localhost unless explicitly configured
2. **Token authentication** — All sensitive endpoints require valid token
3. **Human approval for risky actions** — No dangerous operations without explicit consent
4. **No secrets in code** — Credentials stored in .env, never in source
5. **Audit everything** — All actions logged with timestamp and source
6. **Emergency stop** — Instant pause of all operations when needed

## Authentication

- Admin token generated on first startup
- Token stored in `data/admin_token.txt`
- All API endpoints (except /api/health, /api/doctor) require Bearer token
- ChatGPT bridge requires token validation

## Risk Levels

| Level | Description | Approval Required |
|-------|-------------|-------------------|
| low | Safe local actions | No |
| medium | External actions, moderate risk | Yes |
| high | Dangerous commands, system changes | Yes |
| blocked | Never allowed | Always blocked |

## Blocked Actions

- `delete_all_data`
- `format_disk`
- `exfiltrate_data`

## Dangerous Commands (require approval)

- sudo, rm -rf, chmod 777
- shutdown, reboot
- systemctl stop/restart
- docker rm, docker rmi
- DROP TABLE, DELETE FROM

## External Actions (require approval)

- send_email, send_whatsapp
- publish_social
- make_payment, purchase
- create_account
- activate_workflow

## Rate Limiting

| Source | Limit (per minute) |
|--------|-------------------|
| default | 60 |
| chatgpt | 30 |
| webhook | 10 |
| n8n | 20 |

## Emergency Stop

- Activates via API: `POST /api/emergency-stop`
- CLI: `./hirbhin emergency-stop`
- Dashboard: Emergency Stop section
- Pauses all operations
- Only manual reactivation resumes
- All actions during stop are logged
