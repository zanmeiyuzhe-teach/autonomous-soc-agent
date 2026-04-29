# API Reference

Complete reference for all REST API endpoints in the Autonomous SOC Agent system.

Base URL: `http://localhost:5000/api/v1`

## Pipeline Endpoints

### Run Demo Scenario

```
POST /pipeline/run-demo
```

Execute a preset demo scenario through the full pipeline.

**Request Body:**

```json
{
  "scenario_id": "scenario_1"
}
```

Available scenarios:
- `scenario_1` — Cobalt Strike Beacon Lateral Movement
- `scenario_2` — GoldDragon APT Spear Phishing
- `scenario_3` — Dev Team PowerShell Noise (False Positive)

**Response:**

```json
{
  "run_id": "uuid-string",
  "scenario_id": "scenario_1",
  "status": "completed",
  "triage_result": {
    "classification": "real_attack_signal",
    "severity": "critical",
    "confidence": 0.92,
    "reasoning": "..."
  },
  "enrichment_result": {
    "threat_card": { "...": "..." }
  },
  "attack_chain_result": {
    "narrative": "...",
    "techniques": ["T1059.001", "T1071.001"],
    "confidence": 0.88
  },
  "playbook_result": {
    "playbook_id": "...",
    "steps": [ "..."],
    "requires_approval": false
  },
  "post_incident_result": { "...": "..." }
}
```

### Run Full Pipeline

```
POST /pipeline/run
```

Run the full pipeline on a custom SIEM alert.

**Request Body:**

```json
{
  "alert": {
    "alert_id": "ALT-2025-001",
    "source": "siem",
    "title": "Suspicious PowerShell Execution",
    "description": "Encoded PowerShell command detected on endpoint WIN-PROD-01",
    "severity": "high",
    "host": "WIN-PROD-01",
    "source_ip": "10.0.1.15",
    "timestamp": "2025-01-15T08:30:00Z",
    "raw_data": { "...": "..." }
  }
}
```

**Response:** Same structure as demo, but with real LLM analysis results.

### List Scenarios

```
GET /pipeline/scenarios
```

**Response:**

```json
{
  "scenarios": [
    {
      "scenario_id": "scenario_1",
      "name": "Cobalt Strike Beacon Lateral Movement",
      "description": "...",
      "alert_count": 18,
      "expected_classification": "real_attack_signal"
    },
    "..."
  ]
}
```

## Alert Endpoints

### List All Alerts

```
GET /alerts
```

**Query Parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `severity` | string | Filter by severity: `low`, `medium`, `high`, `critical` |
| `status` | string | Filter by status: `new`, `triaged`, `investigating`, `resolved` |
| `limit` | int | Max results to return (default: 50) |
| `offset` | int | Pagination offset (default: 0) |

**Response:**

```json
{
  "alerts": [
    {
      "id": 1,
      "alert_id": "ALT-001",
      "title": "Suspicious PowerShell Execution",
      "severity": "high",
      "host": "WIN-PROD-01",
      "source_ip": "10.0.1.15",
      "status": "triaged",
      "timestamp": "2025-01-15T08:30:00Z"
    }
  ],
  "total": 56,
  "limit": 50,
  "offset": 0
}
```

### Get Alert Details

```
GET /alerts/<id>
```

**Response:**

```json
{
  "id": 1,
  "alert_id": "ALT-001",
  "title": "...",
  "description": "...",
  "severity": "high",
  "host": "...",
  "raw_data": { "...": "..." },
  "triage_result": {
    "classification": "real_attack_signal",
    "confidence": 0.92
  },
  "timestamp": "..."
}
```

### Run Alert Triage

```
POST /alerts/<id>/triage
```

Run the Alert Triage Agent on a specific alert.

**Response:**

```json
{
  "alert_id": "ALT-001",
  "triage_result": {
    "classification": "real_attack_signal",
    "severity": "critical",
    "confidence": 0.92,
    "reasoning": "Encoded PowerShell with network connection pattern matches Cobalt Strike behavior...",
    "recommendation": "needs_deep_analysis",
    "key_factors": [
      "Host role: production server (not developer workstation)",
      "Pattern: encoded command + outbound C2 connection",
      "Time: outside normal business hours"
    ]
  }
}
```

## Analysis Endpoints

### Run Context Enrichment

```
POST /analysis/<id>/enrich
```

Run the Context Enrichment Agent to gather cross-system data.

**Response:**

```json
{
  "alert_id": "...",
  "threat_card": {
    "host_context": {
      "hostname": "WIN-PROD-01",
      "role": "production_server",
      "os": "Windows Server 2022",
      "recent_logins": ["admin@corp.local", "svc_account@corp.local"]
    },
    "edr_processes": [
      {
        "pid": 3847,
        "name": "powershell.exe",
        "command_line": "powershell -enc Base64String...",
        "parent": "cmd.exe",
        "hash": "a1b2c3d4..."
      }
    ],
    "threat_intel_matches": [
      {
        "hash": "a1b2c3d4...",
        "name": "Cobalt Strike Beacon",
        "confidence": "high",
        "source": "VirusTotal"
      }
    ],
    "dns_history": [
      { "domain": "evil-c2.domain.com", "resolved_ip": "185.xx.xx.xx", "first_seen": "..." }
    ],
    "network_connections": [
      { "dest_ip": "185.xx.xx.xx", "dest_port": 443, "protocol": "HTTPS", "bytes_sent": 2.4MB }
    ]
  },
  "correlations": [
    "Process hash matches Cobalt Strike in threat intel",
    "C2 domain resolves to same IP as network connection destination"
  ]
}
```

### Run Attack Chain Reasoning

```
POST /analysis/<id>/attack-chain
```

Run the Attack Chain Reasoning Agent.

**Response:**

```json
{
  "alert_id": "...",
  "attack_chain": {
    "mapped_techniques": [
      { "id": "T1059.001", "name": "PowerShell", "tactic": "Execution" },
      { "id": "T1071.001", "name": "Web Protocols", "tactic": "Command and Control" }
    ],
    "forward_trace": {
      "prerequisites_found": [
        { "technique": "T1566.001", "evidence": "Email with macro attachment received 2 days prior" }
      ],
      "missing_links": []
    },
    "backward_prediction": {
      "likely_next_steps": [
        { "technique": "T1021", "name": "Remote Services", "probability": 0.78 },
        { "technique": "T1003", "name": "OS Credential Dumping", "probability": 0.85 }
      ]
    },
    "narrative": {
      "story": "Initial access via spear phishing (T1566.001) → execution of malicious macro → PowerShell payload (T1059.001) → C2 communication via HTTPS (T1071.001) → likely lateral movement (T1021) and credential theft (T1003)",
      "confidence": 0.88,
      "severity": "critical",
      "missing_evidence": ["Direct evidence of T1566.001 not found, inferred from timeline"]
    }
  }
}
```

## Playbook Endpoints

### Generate Response Playbook

```
POST /playbooks/<id>
```

Generate a SOAR playbook for the given incident.

**Response:**

```json
{
  "playbook_id": "PB-2025-001",
  "incident_id": "...",
  "techniques_addressed": ["T1059.001", "T1071.001", "T1021", "T1003"],
  "steps": [
    {
      "step_number": 1,
      "name": "Isolate Compromised Host",
      "action": "Network isolation of WIN-PROD-01",
      "command": "block-host --host WIN-PROD-01 --scope full",
      "expected_outcome": "Host removed from network, C2 channel terminated",
      "rollback": "unblock-host --host WIN-PROD-01",
      "risk_level": "medium",
      "auto_approved": false
    }
  ],
  "requires_approval": true,
  "estimated_mttc": "45 minutes"
}
```

### Approve Playbook

```
POST /playbooks/<id>/approve
```

**Request Body:**

```json
{
  "approved_by": "analyst@example.com",
  "notes": "Approved after review of attack chain evidence"
}
```

**Response:**

```json
{
  "playbook_id": "PB-2025-001",
  "status": "approved",
  "approved_by": "analyst@example.com",
  "approved_at": "2025-01-15T09:45:00Z"
}
```

## Incident Review Endpoints

### Run Post-Incident Review

```
POST /incidents/<id>/review
```

**Request Body (optional):**

```json
{
  "mode": "full"    // "full" or "lightweight" (auto-selected based on triage classification)
}
```

**Response:**

```json
{
  "incident_id": "...",
  "review_type": "full",
  "summary": "...",
  "mermaid_diagrams": {
    "sequence": "sequenceDiagram\n  ...",
    "flowchart": "flowchart TD\n  ...",
    "process_tree": "flowchart TD\n  ..."
  },
  "affected_assets": ["WIN-PROD-01", "WIN-PROD-02", "DC-01"],
  "remediation_priority": [
    { "asset": "WIN-PROD-01", "action": "Full rebuild", "priority": "P1" },
    { "asset": "DC-01", "action": "Credential rotation", "priority": "P2" }
  ],
  "defense_gaps": [
    { "technique": "T1566.001", "gap": "No email attachment sandboxing", "recommendation": "Deploy email DLP" },
    { "technique": "T1059.001", "gap": "PowerShell execution policy too permissive", "recommendation": "Enforce Constrained Language Mode" }
  ]
}
```

### Get Incident Review Details

```
GET /incidents/<id>
```

Returns the stored post-incident review for the given incident.

## Dashboard Endpoints

### Dashboard Statistics

```
GET /dashboard/stats
```

**Response:**

```json
{
  "total_alerts": 56,
  "by_severity": {
    "critical": 5,
    "high": 12,
    "medium": 20,
    "low": 19
  },
  "by_classification": {
    "real_attack_signal": 8,
    "needs_deep_analysis": 15,
    "compliance_noise": 18,
    "scanner_false_positive": 15
  },
  "triage_accuracy": 0.913,
  "avg_confidence": 0.82,
  "pipeline_runs": 3
}
```

### Alert Feed

```
GET /dashboard/alert-feed
```

Real-time alert feed for dashboard display.

**Query Parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `limit` | int | Number of recent alerts (default: 20) |

### MITRE Heatmap

```
GET /dashboard/mitre-heatmap
```

**Response:**

```json
{
  "tactics": [
    {
      "name": "Initial Access",
      "techniques": [
        { "id": "T1566", "name": "Phishing", "count": 3, "severity": "high" }
      ]
    }
  ],
  "coverage_percentage": 78
}
```

## Configuration Endpoints

### Health Check

```
GET /config/health
```

**Response:**

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "llm_provider": "mock",
  "database": "connected",
  "uptime_seconds": 3600
}
```

### LLM Status

```
GET /config/llm-status
```

**Response:**

```json
{
  "active_provider": "mock",
  "available_providers": ["mock", "openai", "anthropic", "local"],
  "provider_status": {
    "mock": { "available": true, "configured": true },
    "openai": { "available": false, "configured": false, "reason": "No API key" },
    "anthropic": { "available": false, "configured": false, "reason": "No API key" },
    "local": { "available": false, "configured": false, "reason": "No base URL reachable" }
  }
}
```

### Switch LLM Provider

```
POST /config/switch-provider
```

Switch the active LLM provider at runtime without restarting the server.

**Request Body:**

```json
{
  "provider": "anthropic"
}
```

**Response:**

```json
{
  "previous_provider": "mock",
  "current_provider": "anthropic",
  "status": "switched",
  "message": "LLM provider switched to anthropic"
}
```

> **Note**: The target provider must be properly configured in `.env` with valid API keys/URLs before switching.

## Error Responses

All endpoints return errors in this format:

```json
{
  "error": "Error type",
  "message": "Human-readable error description",
  "details": { "...": "..." }
}
```

Common HTTP status codes:

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad request (invalid JSON, missing required fields) |
| 404 | Resource not found |
| 500 | Internal server error (LLM failure, pipeline error) |