# Getting Started

This guide walks you through installing, configuring, and running the Autonomous SOC Agent system for the first time.

## Prerequisites

- **Python 3.10+** (Python 3.13 recommended)
- **pip** package manager
- An LLM API key (optional — the system runs in Mock mode by default)

## Step 1: Clone the Repository

```bash
git clone https://github.com/<your-username>/autonomous-soc-agent.git
cd autonomous-soc-agent
```

## Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs the core dependencies (Flask, Pydantic, structlog, etc.). LLM provider packages (openai, anthropic) are optional — install them only if you plan to use a real LLM:

```bash
# For OpenAI
pip install openai

# For Anthropic
pip install anthropic
```

## Step 3: Configure Environment Variables

Copy the example configuration:

```bash
cp .env.example .env
```

For your first run, the default Mock mode works out of the box — no API key needed. The `.env` file defaults:

```ini
LLM_PROVIDER=mock        # Uses pre-defined responses for demo
```

To use a real LLM, see [configuration.md](configuration.md) for detailed settings.

## Step 4: Launch the System

```bash
python run.py
```

You should see:

```
 * Running on http://127.0.0.1:5000
 * Restarting with stat
```

Open http://localhost:5000 in your browser.

## Step 5: Explore the Web UI

The system provides a dark SOC-themed dashboard with these pages:

| Page | URL | Description |
|------|-----|-------------|
| Dashboard | `/` | Overview statistics, alert feed, MITRE heatmap |
| Alerts | `/alerts` | List all alerts with severity filters |
| Alert Detail | `/alerts/<id>` | Single alert with triage result |
| Analysis | `/analysis` | Context enrichment and attack chain results |
| Attack Chain | `/attack-chain/<id>` | Visual attack chain with Mermaid diagrams |
| Playbook | `/playbook/<id>` | Generated SOAR playbook with approve button |
| Incident Review | `/incident-review/<id>` | Post-incident review report |
| MITRE Matrix | `/mitre-matrix` | ATT&CK tactics/techniques heatmap |
| Demo | `/demo` | One-click scenario runner |
| Config | `/config` | LLM provider status and switching |

## Step 6: Run Demo Scenarios

Visit the **Demo** page (`/demo`) and click any of the 3 preset scenarios:

### Scenario 1: Cobalt Strike Beacon Lateral Movement

Tests the full pipeline with auto-response:
- Alert: Suspicious PowerShell executing encoded commands
- Triage: Classified as real attack signal (needs deep analysis)
- Enrichment: EDR process tree + threat intel matching Cobalt Strike hash
- Attack Chain: T1059.001 → T1071.001 → T1021 → T1003 (credential dump → lateral movement)
- Playbook: Auto-isolate + credential rotation (confidence >85%, severity critical)
- Post-Incident: Full review with Mermaid sequence diagram

### Scenario 2: GoldDragon APT Spear Phishing

Tests backward attack chain prediction:
- Alert: Unusual email attachment execution
- Attack Chain: T1566.001 → T1204.002 → T1059 → T1082 (spear phishing → execution → discovery)
- Demonstrates how the system predicts attacker next steps

### Scenario 3: Development Team PowerShell Noise

Tests false positive classification:
- Alert: PowerShell script execution on developer workstation
- Triage: Correctly classified as `compliance_noise` using CoT reasoning (host role = developer, known safe pattern)
- Post-Incident: Lightweight review only

## Step 7: Use the API

You can also run scenarios via the REST API:

```bash
# Run a demo scenario
curl -X POST http://localhost:5000/api/v1/pipeline/run-demo \
  -H "Content-Type: application/json" \
  -d '{"scenario_id": "scenario_1"}'

# List all alerts
curl http://localhost:5000/api/v1/alerts

# Check system health
curl http://localhost:5000/api/v1/config/health
```

See [api-reference.md](api-reference.md) for the complete API documentation.

## Next Steps

- [Configure a real LLM provider](configuration.md) for production-quality analysis
- [Understand the architecture](architecture.md) to customize agents
- [Contribute](../CONTRIBUTING.md) improvements and new features

## Troubleshooting

### "No module named 'flask'"

Run `pip install -r requirements.txt` again. Ensure you're in the project root directory.

### "Port 5000 already in use"

Set a custom port in `.env`:

```ini
PORT=8080
```

### "LLM API key not configured"

If you set `LLM_PROVIDER=openai` or `anthropic` but forgot the API key, the system will fall back to Mock mode. Check your `.env` file and ensure the key is set.

### Database errors

The system auto-creates `instance/soc_agent.db` on first run. If you encounter schema issues, delete the database file and restart:

```bash
rm instance/soc_agent.db
python run.py
```