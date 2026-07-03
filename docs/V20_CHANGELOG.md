# HIRBHIN COMMAND CENTER OS V20 — Changelog

## V20.0.0 — 2026-07-03

### New Features
- **Unified Command Protocol**: Single entry point for all commands from any source
- **ChatGPT Remote Operator Bridge**: Send commands from ChatGPT to local system
- **Secure API Gateway**: Token-authenticated, rate-limited local API
- **Approval System**: Human approval workflow for risky operations
- **Module Registry**: Central tracking of all system modules and health
- **Emergency Stop**: Instant pause of all operations
- **Security Core**: Authentication, risk assessment, safety policies
- **Unified Dashboard**: 18-section command center interface
- **CLI Tool**: Full command-line interface for system management
- **Real-world Flows**: Predefined workflow templates

### Architecture Changes
- Consolidated all V19 modules into unified V20 architecture
- Added `core/` directory with security, command protocol, approvals, registry, gateway, bridge
- Added `integrations/` directory for n8n, Odysseus, Hermes, Ollama adapters
- Added `workflows/real_world_flows/` for operational templates
- Added `tests/v20/` comprehensive test suite
- Added shell scripts: start.sh, stop.sh, status.sh, diagnose.sh, repair.sh, backup.sh

### Security
- Token-based authentication for all sensitive endpoints
- Risk assessment for every command
- Emergency stop mechanism
- No secrets in code or releases
- Local-only API by default

### API Endpoints
- `GET /api/health` — System health check
- `GET /api/status` — Full system status
- `GET /api/dashboard/overview` — Dashboard data
- `POST /api/command` — Send commands
- `GET /api/command` — List commands
- `POST /api/command/{id}/simulate` — Simulate command
- `POST /api/command/{id}/approve` — Approve command
- `POST /api/command/{id}/reject` — Reject command
- `GET /api/approvals` — List approvals
- `POST /api/approvals/{id}/approve` — Approve action
- `GET /api/modules` — List modules
- `POST /chatgpt/command` — ChatGPT bridge
- `POST /api/emergency-stop` — Emergency stop
- `POST /api/resume-after-emergency` — Resume operations
