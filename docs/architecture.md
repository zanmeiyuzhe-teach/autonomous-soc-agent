# Architecture

This document explains the system architecture, agent design, and core innovations in the Autonomous SOC Agent system.

## System Overview

The Autonomous SOC Agent is a multi-agent pipeline system that transforms raw SIEM alerts into actionable incident responses through six specialized agents. Each agent is an independent reasoning unit powered by LLM-based Chain-of-Thought (CoT) analysis, coordinated by an Orchestrator that implements confidence-based branching logic.

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        SIEM Alert Input                         │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                   1. Alert Triage Agent                         │
│  CoT reasoning → classification + severity + confidence        │
│  Output: triage_result {classification, severity, confidence}  │
└─────────────────────────┬───────────────────────────────────────┘
                          │
              ┌───────────┴───────────┐
              │                       │
    False Positive / Noise    Needs Deep Analysis
              │                       │
              ▼                       ▼
┌─────────────────────┐   ┌──────────────────────────────────────┐
│ 5b. Lightweight     │   │       2. Context Enrichment Agent    │
│ Post-Incident       │   │  Parallel cross-system queries       │
│ Review              │   │  (EDR + ThreatIntel + AD + DNS +     │
│                     │   │   Traffic) → Threat Card              │
│                     │   └──────────────┬───────────────────────┘
│                     │                  │
│                     │                  ▼
│                     │   ┌──────────────────────────────────────┐
│                     │   │   3. Attack Chain Reasoning Agent    │
│                     │   │  4-step recursive causal reasoning   │
│                     │   │  mapped to MITRE ATT&CK              │
│                     │   │  Output: Attack Narrative            │
│                     │   │  {techniques, confidence, narrative} │
│                     │   └──────────────┬───────────────────────┘
│                     │                  │
│                     │        ┌─────────┴─────────┐
│                     │        │                   │
│                     │  Confidence >85%     Confidence ≤85%
│                     │  + Critical           │
│                     │        │               │
│                     │        ▼               ▼
│                     │  ┌──────────┐   ┌───────────────────┐
│                     │  │ 4. Auto  │   │ Push Notification │
│                     │  │ Playbook │   │ (Slack/DingTalk/  │
│                     │  │          │   │  Feishu) → Manual │
│                     │  │          │   │ Review → Approve  │
│                     │  └────┬─────┘   └─────────┬─────────┘
│                     │       │                   │
│                     │       └───────────┬───────┘
│                     │                   │
│                     │                   ▼
│                     │   ┌──────────────────────────────────────┐
│                     │   │    5a. Post-Incident Review Agent    │
│                     │   │  Full mode: Mermaid diagrams +       │
│                     │   │  defense gap analysis                │
│                     │   └──────────────────────────────────────┘
└─────────────────────┘
```

## Agent Design

### Base Agent Pattern

`BaseAgent` (`app/agents/base_agent.py`) defines the standard agent interface:

- **`execute(input_data)`** — Entry point that validates input, calls `process()`, and wraps the result in an `AgentResult`
- **`validate_input(input_data)`** — Basic input type validation (ensures dict input)
- **`process(validated_input)`** — Abstract method, each agent implements its own logic. Raises `NotImplementedError` if not overridden.

```python
class BaseAgent:
    def execute(self, input_data: dict) -> AgentResult:
        validated = self.validate_input(input_data)
        result = self.process(validated)
        return AgentResult(agent_id=self.agent_id, output_data=result, ...)

    def validate_input(self, input_data: dict) -> dict:
        if not isinstance(input_data, dict):
            raise ValueError(...)

    def process(self, validated_input: dict) -> dict:
        raise NotImplementedError(...)
```

All six agents inherit from `BaseAgent` and override `process()` with their LLM-based reasoning logic.

### Agent 1: Alert Triage

**File**: `app/agents/alert_triage.py`

Uses Chain-of-Thought (CoT) reasoning to classify alerts into four categories:

| Classification | Meaning | Next Step |
|----------------|---------|-----------|
| `scanner_false_positive` | Known scanner artifact, no real threat | Lightweight review |
| `compliance_noise` | Policy violation but not an attack | Lightweight review |
| `real_attack_signal` | Confirmed attack with clear evidence | Deep analysis |
| `needs_deep_analysis` | Ambiguous, requires more context | Context enrichment |

Key reasoning factors:
- **Host role context** — developer workstation vs. production server
- **Alert volume patterns** — recurring vs. isolated
- **Time patterns** — business hours vs. after-hours
- **Known false-positive signatures** — scanner patterns, admin tools

Prompt template: `app/agents/prompts/triage_prompts.py`

### Agent 2: Context Enrichment

**File**: `app/agents/context_enrichment.py`

Performs parallel cross-system queries using `concurrent.futures.ThreadPoolExecutor`:

| Data Source | Query | Purpose |
|-------------|-------|---------|
| EDR | Process tree | Execution evidence, parent-child relationships |
| Threat Intelligence | Hash/IP/domain lookup | Known malware, APT attribution |
| Active Directory | User context | Privileged accounts, recent changes |
| DNS | Resolution history | C2 domain indicators |
| Network Traffic | Connection mirror | Data exfiltration, lateral movement evidence |

The agent correlates findings across sources (e.g., process hash matching threat intel, C2 domain matching network connections) and produces a **Threat Card** — a structured summary of all relevant context.

Prompt template: `app/agents/prompts/enrichment_prompts.py`

### Agent 3: Attack Chain Reasoning (Core Innovation)

**File**: `app/agents/attack_chain.py`

The system's core innovation — four-step recursive causal reasoning mapped to the MITRE ATT&CK framework:

**Step 1 — Technique Mapping:**
- Maps alert keywords and context to ATT&CK technique IDs
- Uses `app/core/mitre_data.py` for in-memory lookup across 14 tactics and 70+ techniques
- Keyword-based fallback when LLM classification fails

**Step 2 — Forward Trace (Prerequisite Search):**
- Searches MITRE technique relationship graph for prerequisite behaviors
- Example: "T1003 (Credential Dumping) typically follows T1059 (Command Execution)"
- Uses `app/data/mitre_attack/technique_relationships.json` for relationship data
- Identifies missing prerequisite evidence (potential blind spots)

**Step 3 — Backward Prediction (Next-Step Forecast):**
- Predicts attacker next steps based on typical attack progression
- Example: "Credential theft (T1003) → lateral movement (T1021)"
- Each prediction includes probability estimate
- Helps analysts proactively hunt for undiscovered attack stages

**Step 4 — Narrative Synthesis:**
- Combines mapping, forward trace, and backward prediction into an Attack Narrative
- Includes: confidence score, severity rating, missing link annotations
- The narrative tells the complete attack story in natural language

Prompt template: `app/agents/prompts/attack_chain_prompts.py`

### Agent 4: Response Playbook Generator

**File**: `app/agents/playbook_generator.py`

Dynamically generates SOAR playbooks based on the specific attack technique combination (not static templates). Each playbook step includes:

- **CLI commands/API calls** — specific actions to execute
- **Expected outcomes** — what success looks like
- **Rollback procedures** — how to undo if the action was wrong
- **Risk levels** — potential impact of the action
- **Auto-approval flag** — whether this step can execute without human approval

The confidence threshold from the Orchestrator determines whether the playbook requires manual approval.

Prompt template: `app/agents/prompts/playbook_prompts.py`

### Agent 5: Post-Incident Review

**File**: `app/agents/post_incident.py`

Two modes based on triage classification:

| Mode | Trigger | Output |
|------|---------|--------|
| **Full** | Real attack / needs analysis | Mermaid sequence diagrams, affected assets, remediation priority matrix, ATT&CK defense gap analysis |
| **Lightweight** | False positive / noise | Brief summary, no deep analysis |

Full mode generates:
- **Mermaid sequence diagrams** — visual attack timeline (via `app/utils/mermaid_builder.py`)
- **Mermaid flowcharts** — attack chain visualization
- **Mermaid process trees** — EDR execution hierarchy
- **Affected asset inventory** — all compromised systems
- **Remediation priority matrix** — P1/P2/P3 actions
- **Defense gap analysis** — ATT&CK techniques the organization cannot currently detect/prevent

Prompt template: `app/agents/prompts/post_incident_prompts.py`

### Agent 6: Orchestrator

**File**: `app/agents/orchestrator.py`

Coordinates the five sub-agents and implements confidence-based branching:

```python
if classification in ["scanner_false_positive", "compliance_noise"]:
    # Lightweight path: skip enrichment, attack chain, playbook
    result = lightweight_post_incident_review(triage_result)

elif classification in ["real_attack_signal", "needs_deep_analysis"]:
    # Deep analysis path
    enrichment = context_enrichment(alert)
    attack_chain = attack_chain_reasoning(alert, enrichment)

    if confidence > threshold and severity == "critical":
        # Auto-response path
        playbook = generate_playbook(attack_chain)
        if AUTO_EXECUTE_CRITICAL:
            execute_playbook(playbook)
    else:
        # Manual review path
        notify(analysts, attack_chain, playbook)
        # Wait for approval
        playbook = generate_playbook(attack_chain, requires_approval=True)

    post_incident_review(alert, attack_chain, playbook)
```

Prompt template: `app/agents/prompts/orchestrator_prompts.py`

## Core Infrastructure

### LLM Client

**File**: `app/core/llm_client.py`

Unified multi-provider client that abstracts LLM calls:

- All agents use `LLMClient.generate()` for consistent interface
- Provider-specific implementations in `app/core/llm_providers/`
- Mock provider returns pre-defined responses for demo/testing
- Runtime provider switching via API

### Structured Output Parser

**File**: `app/core/structured_output.py`

Four-strategy parser to handle varied LLM output formats:

| Strategy | Method | When Used |
|----------|--------|-----------|
| Direct JSON | Parse raw JSON string | LLM returns clean JSON |
| Code Block Extraction | Extract from ```json``` blocks | LLM wraps JSON in markdown |
| Brace Matching | Find balanced `{}` in response | LLM mixes JSON with text |
| Fallback | Regex-based field extraction | All other cases |

This ensures reliable parsing regardless of LLM provider or model output style.

### Data Models

**File**: `app/core/data_models.py`

25+ Pydantic models for structured data throughout the pipeline:

- `SIEMAlert` — input alert schema
- `TriageResult` — triage classification output
- `ThreatCard` — enrichment result
- `AttackNarrative` — attack chain story
- `PlaybookStep` — individual playbook action
- `PostIncidentReview` — full review report
- `PipelineResult` — complete pipeline output

### MITRE ATT&CK Data Engine

**File**: `app/core/mitre_data.py`

In-memory query engine loading from three JSON files:

| File | Content |
|------|---------|
| `tactics.json` | 14 ATT&CK tactics with descriptions |
| `enterprise_attack_simplified.json` | 70+ techniques with detection guidance |
| `technique_relationships.json` | Prerequisite and next-stage relationships with APT group attribution |

Provides:
- `search_techniques(keywords)` — keyword-based technique lookup
- `get_prerequisites(technique_id)` — forward trace data
- `get_next_stages(technique_id)` — backward prediction data
- `get_technique_details(technique_id)` — full technique info

## Notification System

**File**: `app/core/notification.py`

Webhook-based notification service supporting:

- **Slack** — Incoming Webhook with JSON payload
- **DingTalk** — Custom Robot with optional sign verification
- **Feishu** — Custom Bot with interactive card messages

Notifications are triggered when:
- Confidence ≤ threshold (manual review needed)
- Critical-severity playbook requires approval

## Database Persistence

**File**: `app/models/models.py`

Three SQLAlchemy models for persistent storage:

| Model | Purpose |
|-------|---------|
| `AlertRecord` | Stores all alerts with triage results |
| `PipelineRunRecord` | Stores complete pipeline execution results |
| `AgentLogRecord` | Stores individual agent execution logs |

Default database: SQLite (`instance/soc_agent.db`). Supports PostgreSQL and MySQL via `DATABASE_URI` config.

## Simulated Data Service

**File**: `app/services/simulated_data_service.py`

Provides realistic mock data for the demo scenarios:

- 56 SIEM alerts across 3 scenarios
- EDR process tree data with parent-child relationships
- Threat intelligence with known malware hashes
- Active Directory user context
- DNS resolution history
- Network traffic mirror data
- 3 complete incident case definitions