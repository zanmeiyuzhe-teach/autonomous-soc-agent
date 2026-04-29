# Configuration Guide

This document covers all configurable parameters for the Autonomous SOC Agent system.

## Configuration Method

All configuration is done through environment variables. Create a `.env` file in the project root (copy from `.env.example`):

```bash
cp .env.example .env
```

The system loads `.env` automatically via `python-dotenv` on startup.

## LLM Provider Configuration

### Provider Selection

```ini
LLM_PROVIDER=mock          # mock | openai | anthropic | local
```

| Provider | Requires API Key | Description |
|----------|-----------------|-------------|
| `mock` | No | Uses pre-defined responses. Ideal for demos and testing. |
| `openai` | Yes | OpenAI GPT models (gpt-4o, gpt-4o-mini, etc.) |
| `anthropic` | Yes | Anthropic Claude models (Claude Sonnet, etc.) |
| `local` | No* | Local models via Ollama/vLLM (OpenAI-compatible API) |

*No remote API key, but requires a local model server running.

### OpenAI Configuration

```ini
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o-mini              # or gpt-4o, gpt-4-turbo
OPENAI_BASE_URL=https://api.openai.com/v1  # or custom endpoint
OPENAI_MAX_TOKENS=2000
OPENAI_TEMPERATURE=0.3                # lower = more deterministic
```

> **Tip**: For security analysis, use `TEMPERATURE=0.1~0.3` for more consistent, deterministic reasoning. Higher temperatures may produce creative but less reliable classifications.

### Anthropic Configuration

```ini
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxx
ANTHROPIC_MODEL=claude-sonnet-4-20250514   # or claude-haiku-4-5-20251001
ANTHROPIC_MAX_TOKENS=2000
```

### Local Model Configuration (Ollama / vLLM)

```ini
LLM_PROVIDER=local
LOCAL_LLM_BASE_URL=http://localhost:11434/v1    # Ollama default
LOCAL_LLM_MODEL=qwen2.5:7b                       # any locally available model
LOCAL_LLM_API_KEY=ollama                          # placeholder for Ollama
LOCAL_LLM_MAX_TOKENS=2000
```

Common local model servers:

| Server | Default URL | Notes |
|--------|-------------|-------|
| Ollama | `http://localhost:11434/v1` | Most popular, easy setup |
| vLLM | `http://localhost:8000/v1` | High-performance inference |
| LM Studio | `http://localhost:1234/v1` | GUI-based local model runner |

Recommended local models for security analysis:
- **Qwen2.5 7B/14B** — good Chinese + English reasoning
- **Llama 3.1 8B** — solid English analysis
- **Mistral 7B** — fast inference, adequate reasoning

### Switching Providers at Runtime

You can switch LLM providers without restarting the server:

```bash
curl -X POST http://localhost:5000/api/v1/config/switch-provider \
  -H "Content-Type: application/json" \
  -d '{"provider": "anthropic"}'
```

## Orchestrator Configuration

### Confidence Threshold

```ini
CONFIDENCE_THRESHOLD=0.85
```

Controls the branching logic in the Orchestrator:

- **Confidence > threshold AND severity = critical** → Auto-response path (playbook executes without human approval)
- **Confidence ≤ threshold** → Manual review path (push notification to analysts for approval)

Adjust this based on your risk tolerance:
- **Conservative (0.90+)**: Fewer auto-responses, more human oversight
- **Aggressive (0.70-)**: More auto-responses, faster MTTR but higher risk of wrong actions

### Auto-Execute Critical Alerts

```ini
AUTO_EXECUTE_CRITICAL=false    # true | false
```

When `true`, playbooks for critical-severity alerts with confidence above threshold execute automatically. When `false`, even high-confidence critical playbooks require manual approval.

> **Warning**: Enable `AUTO_EXECUTE_CRITICAL=true` only in environments where automated isolation/blocking is safe. In production networks, false positives can cause significant disruption.

## Notification Configuration

### Channel Selection

```ini
NOTIFICATION_CHANNEL=slack      # slack | dingtalk | feishu
```

### Slack

```ini
NOTIFICATION_CHANNEL=slack
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/Txxxx/Bxxxx/xxxx
```

Setup: Create an Incoming Webhook in your Slack workspace → [Slack API Docs](https://api.slack.com/messaging/webhooks)

### DingTalk (钉钉)

```ini
NOTIFICATION_CHANNEL=dingtalk
DINGTALK_WEBHOOK_URL=https://oapi.dingtalk.com/robot/send?access_token=xxxx
DINGTALK_SECRET=SECxxxx          # sign verification key (optional but recommended)
```

Setup: Create a Custom Robot in your DingTalk group → [DingTalk Robot Docs](https://open.dingtalk.com/document/robots/custom-robot-access)

### Feishu (飞书)

```ini
NOTIFICATION_CHANNEL=feishu
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxxx
```

Setup: Create a Custom Bot in your Feishu group → [Feishu Bot Docs](https://open.feishu.cn/document/ukTMukTMukTM/ucTM5YjL3ETO24yNxkjN)

## Database Configuration

```ini
DATABASE_URI=sqlite:///soc_agent.db    # default SQLite
SECRET_KEY=dev-secret-key-change-in-production
```

For production, use a proper database:

```ini
# PostgreSQL
DATABASE_URI=postgresql://user:password@localhost:5432/soc_agent

# MySQL
DATABASE_URI=mysql://user:password@localhost:3306/soc_agent
```

> **Important**: Always change `SECRET_KEY` in production. Generate a strong secret: `python -c "import secrets; print(secrets.token_hex(32))"`

## Flask Configuration

```ini
FLASK_ENV=development    # development | production
PORT=5000                # custom port
```

## Configuration Priority

Settings are loaded in this order (later overrides earlier):

1. Default values in `config.py`
2. `.env` file (via python-dotenv)
3. System environment variables
4. Runtime API changes (`/api/v1/config/switch-provider`)

## Verifying Configuration

Check your current configuration:

```bash
curl http://localhost:5000/api/v1/config/health
curl http://localhost:5000/api/v1/config/llm-status
```

The health endpoint returns the system status, and `llm-status` shows the active provider and connectivity.