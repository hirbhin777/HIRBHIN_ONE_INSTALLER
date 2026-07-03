# HIRBHIN COMMAND CENTER OS V20 — Operations Manual

## System Architecture

```
User Input Sources:
  - Dashboard (http://localhost:8010)
  - CLI (./hirbhin command "...")
  - ChatGPT Bridge (POST /chatgpt/command)
  - n8n Webhooks
  - Voice
  - API Direct

         |
         v
  ┌──────────────────────┐
  │  API Gateway         │
  │  (Token + Rate Limit)│
  └──────────┬───────────┘
             |
             v
  ┌──────────────────────┐
  │  Command Protocol    │
  │  (Validate/Classify) │
  └──────────┬───────────┘
             |
             v
  ┌──────────────────────┐
  │  Security Core       │
  │  (Risk Assessment)   │
  └──────────┬───────────┘
             |
        ┌────┴────┐
        v         v
   ┌────────┐ ┌────────┐
   │ Safe   │ │ Risky  │
   │ Execute│ │ Approve│
   └────────┘ └────────┘
             |
             v
  ┌──────────────────────┐
  │  Target Module       │
  │  (Operations/Sales/  │
  │   Finance/etc)       │
  └──────────┬───────────┘
             |
             v
  ┌──────────────────────┐
  │  Audit + Report      │
  └──────────────────────┘
```

## Service Management

| Command | Action |
|---------|--------|
| `./start.sh` | Start all services |
| `./stop.sh` | Stop all services |
| `./status.sh` | Check system health |
| `./diagnose.sh` | Run full diagnostics |
| `./repair.sh` | Rebuild and restart |
| `./backup.sh` | Create backup |

## Docker Services

| Service | Port | Profile | Purpose |
|---------|------|---------|---------|
| hirbhin-one | 8010 | always | Main API + Dashboard |
| ollama | 11434 | ai | Local LLM inference |
| open-webui | 3000 | ai | Chat UI for Ollama |
| n8n | 5678 | automation | Workflow automation |

## Monitoring

### Health Check
```bash
curl http://localhost:8010/api/health
```

### Module Health
```bash
curl http://localhost:8010/api/modules/health
```

### Emergency Status
```bash
curl http://localhost:8010/api/emergency-status
```

## Backup & Restore

### Create Backup
```bash
./backup.sh
# or: curl -X POST http://localhost:8010/api/system/backup
```

### Backup Location
Backups stored in `data/backups/` as `.tar.gz` files.

## Troubleshooting

### System won't start
1. Check Docker: `docker compose ps`
2. Check logs: `./hirbhin logs`
3. Run diagnostics: `./hirbhin doctor`
4. Try repair: `./repair.sh`

### API not responding
1. Check if running: `./hirbhin status`
2. Check port: `curl http://localhost:8010/api/health`
3. Check Docker: `docker compose ps`

### Emergency stop active
1. Check status: `./hirbhin status`
2. Resume: `./hirbhin resume`
