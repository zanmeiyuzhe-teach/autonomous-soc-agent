# Security Policy

## Reporting Vulnerabilities

**Do not report security vulnerabilities through public GitHub issues.**

Instead, please report them via:

- **GitHub Security Advisory**: Use the [Report a vulnerability](../../security/advisories/new) feature
- **Email**: Send details to the repository maintainer privately 208517551@qq.com

You should receive a response within 48 hours. If you don't, please follow up to ensure your message was received.

## What to Include

Please include as much of the following information as possible:

- **Type of issue** — injection, XSS, privilege escalation, data exposure, etc.
- **Affected component** — which file, endpoint, or agent is vulnerable
- **Steps to reproduce** — detailed instructions with URLs, inputs, and screenshots
- **Impact** — what an attacker could achieve
- **Possible mitigation** — your suggested fix (if you have one)

## Disclosure Policy

- We ask that you give us **90 days** to resolve the issue before public disclosure
- We will acknowledge your report promptly and keep you updated on progress
- We will credit you in the fix announcement (unless you prefer to remain anonymous)

## Security Considerations for This Project

### LLM API Keys

- Never commit `.env` files or API keys to the repository
- The `.gitignore` excludes `.env` by default
- Use environment variables for all sensitive configuration

### Webhook URLs

- Slack/DingTalk/Feishu webhook URLs are secrets — do not share or commit them
- DingTalk supports sign verification (`DINGTALK_SECRET`) — enable it for production

### Auto-Execute Critical

- `AUTO_EXECUTE_CRITICAL=true` can cause real network isolation in production
- Only enable in environments where automated blocking is safe and expected
- Always review playbooks before approving in production networks

### Database

- Change `SECRET_KEY` from the default value in production
- Use PostgreSQL/MySQL instead of SQLite for production deployments
- The database stores alert data and pipeline results — treat it as sensitive

### Input Validation

- The API accepts SIEM alert data — validate all inputs at system boundaries
- Pydantic models provide structured validation for agent inputs/outputs
- The structured output parser handles varied LLM formats safely

## Supported Versions

| Version | Status |
|---------|--------|
| 1.0.x | Active development |

Security updates will be applied to the current release.
