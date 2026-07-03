# HIRBHIN COMMAND CENTER OS V20 — Daily Use Guide

## Quick Start

```bash
# Start the system
./start.sh

# Open dashboard
# http://localhost:8010

# Check status
./hirbhin status

# Send a command
./hirbhin command "Give me my daily report"

# Check approvals
./hirbhin approvals

# Emergency stop
./hirbhin emergency-stop
```

## Sending Commands

### From Dashboard
1. Open http://localhost:8010
2. Type command in the input field
3. Press Enter or click Send
4. View result in the modal

### From CLI
```bash
./hirbhin command "Create a campaign for Nutrijugoso"
./hirbhin command "Check system status"
./hirbhin command "Create a company for bots IA to restaurants"
```

### From ChatGPT
1. Open ChatGPT
2. Paste: "Send this command to my local system: [your command]"
3. The bridge will process it through the command protocol

## Daily Workflow

### Morning
1. Check system: `./hirbhin status`
2. Review approvals: `./hirbhin approvals`
3. Send daily report: `./hirbhin command "Daily report"`

### During Work
1. Send commands as needed
2. Review approvals when prompted
3. Check module health: `./hirbhin modules`

### End of Day
1. Create backup: `./hirbhin backup`
2. Run diagnostics: `./hirbhin doctor`
3. Review command history in dashboard

## Emergency Procedures

### Emergency Stop
```bash
./hirbhin emergency-stop
# or from dashboard: Emergency Stop > DETENER TODO
```

### Resume After Emergency
```bash
./hirbhin resume
# or from dashboard: Resume Operations
```

## Command Examples

| Command | Intent | Risk |
|---------|--------|------|
| "Daily report" | daily_report | low |
| "Check system" | system_status | low |
| "Create company X" | business_creation | low |
| "Create campaign for X" | content_creation | medium |
| "Research opportunities" | research_task | low |
| "Analyze finances" | finance_analysis | low |
