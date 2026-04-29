# Contributing to Autonomous SOC Agent

Thank you for your interest in contributing! This guide covers the contribution workflow and coding standards.

## How to Contribute

### Report Issues

- Open a [GitHub Issue](../../issues) with a clear title and description
- Include steps to reproduce, expected behavior, and actual behavior
- Tag with appropriate labels (bug, feature, documentation, etc.)

### Suggest Features

- Open a [GitHub Issue](../../issues/new) with the `feature` label
- Describe the use case, expected behavior, and why it's valuable
- Wait for discussion before implementing

### Submit Code Changes

1. **Fork** the repository
2. **Create a branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** with clear, focused commits
4. **Test** your changes locally:
   ```bash
   python run.py  # verify the system still works
   pytest         # run tests (when available)
   ```
5. **Push** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```
6. **Open a Pull Request** against `main`

## Code Style

### Python

- Follow **PEP 8** conventions
- Use **type hints** for function signatures (the project uses Pydantic extensively)
- **No excessive comments** — write self-documenting code with clear variable names
- Maximum line length: 120 characters

### Project Patterns

- **Agents**: All agents inherit from `BaseAgent` and implement `process()`
- **Data Models**: Use Pydantic v2 models in `app/core/data_models.py`
- **API Endpoints**: Follow the Blueprint pattern in `app/api/v1/`
- **Prompts**: Keep prompt templates in `app/agents/prompts/` — do not hardcode in agent logic

### Commit Messages

Use clear, descriptive commit messages:

```
feat: add custom alert input endpoint
fix: handle empty EDR response in enrichment agent
docs: update API reference for new endpoints
refactor: extract common validation logic from agents
test: add unit tests for attack chain reasoning
```

Prefixes:
- `feat:` — new feature
- `fix:` — bug fix
- `docs:` — documentation changes
- `refactor:` — code restructuring
- `test:` — test additions
- `chore:` — maintenance (dependencies, configs)

## Areas to Contribute

### High Priority

- **Unit tests** — the `tests/` directory has structure but no test files yet
- **LLM provider improvements** — better prompt templates, new providers
- **Real data integration** — connectors for actual SIEM/EDR systems
- **Docker support** — Dockerfile and docker-compose.yml

### Medium Priority

- **New demo scenarios** — additional attack chain scenarios
- **Dashboard improvements** — more visualizations, filtering
- **Configuration validation** — better error messages for invalid configs
- **Performance optimization** — caching, async LLM calls

### Low Priority

- **Internationalization** — multi-language UI support
- **Custom agent templates** — user-defined agent patterns
- **Export formats** — PDF/HTML report generation

## Pull Request Review

PRs are reviewed for:

1. **Correctness** — does the change work as described?
2. **Code quality** — follows project patterns, no security issues
3. **Documentation** — API changes include updated docs
4. **No breaking changes** — or clearly documented migration path

## Development Setup

```bash
# Clone and setup
git clone https://github.com/<your-username>/autonomous-soc-agent.git
cd autonomous-soc-agent
pip install -r requirements.txt

# Install optional LLM packages for testing
pip install openai anthropic

# Run in development mode
python run.py
```

## Questions?

Open a [GitHub Issue](../../issues) with the `question` label, or start a [Discussion](../../discussions).