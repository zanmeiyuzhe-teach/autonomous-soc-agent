"""自主安全运营多智能体系统 - Pydantic数据模型"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SIEMAlert(BaseModel):
    """SIEM原始告警"""
    alert_id: str
    timestamp: str
    source_host: str
    source_ip: str
    alert_type: str
    severity: str = "medium"
    description: str
    raw_log: str = ""
    related_alerts_count_24h: int = 0
    source_host_role: str = "unknown"


class TriageResult(BaseModel):
    """告警分诊结果"""
    alert_id: str
    classification: str  # scanner_false_positive / compliance_noise / real_attack_signal / needs_deep_analysis
    confidence_score: float = Field(ge=0.0, le=1.0)
    priority: str  # low / medium / high / critical
    cot_reasoning: list[str] = []
    context_factors: dict = {}
    recommended_next_agent: str


class EDRProcess(BaseModel):
    """EDR进程信息"""
    pid: int
    name: str
    parent_pid: int
    parent_name: str
    command_line: str
    hash: str
    start_time: str
    user: str


class ThreatIntelResult(BaseModel):
    """威胁情报查询结果"""
    source: str
    threat_level: str = "unknown"
    tags: list[str] = []
    malicious_votes: int = 0
    total_votes: int = 0
    associated_groups: list[str] = []
    description: str = ""


class ADUserContext(BaseModel):
    """AD域用户上下文"""
    display_name: str = ""
    department: str = ""
    role: str = ""
    groups: list[str] = []
    privilege_level: str = "standard"
    recent_behavior_flags: list[str] = []


class DNSRecord(BaseModel):
    """DNS解析记录"""
    domain: str
    resolved_ip: str
    first_seen: str
    last_seen: str
    record_type: str = "A"


class TrafficConnection(BaseModel):
    """网络流量连接"""
    timestamp: str
    destination_ip: str
    destination_port: int
    protocol: str
    bytes_sent: int = 0
    domain: str = ""


class ThreatCard(BaseModel):
    """威胁证据卡片 - 上下文富化汇总"""
    alert_id: str
    edr_data: list[EDRProcess] = []
    threat_intel_matches: list[ThreatIntelResult] = []
    ad_user_context: Optional[ADUserContext] = None
    traffic_connections: list[TrafficConnection] = []
    dns_history: list[DNSRecord] = []
    enrichment_summary: str = ""
    risk_indicators: list[str] = []
    data_sources_queried: list[str] = []


class MITRETechniqueRef(BaseModel):
    """MITRE ATT&CK技术引用"""
    id: str
    name: str
    tactic: str


class EvidenceReference(BaseModel):
    """证据引用"""
    source: str
    data_point: str
    timestamp: str = ""


class AttackStage(BaseModel):
    """攻击阶段(前溯证据或后推预测)"""
    technique_id: str
    technique_name: str
    tactic: str
    evidence: list[EvidenceReference] = []
    confidence: float = 0.0
    is_predicted: bool = False
    missing: bool = False


class MissingLinkAnnotation(BaseModel):
    """缺失环节标注"""
    technique_id: str
    expected_evidence_type: str
    reasoning: str
    risk_if_missing: str = ""


class AttackTimelineEntry(BaseModel):
    """攻击时间线条目"""
    timestamp: str
    technique_id: str
    technique_name: str
    description: str
    confidence: float = 0.0


class AttackNarrative(BaseModel):
    """攻击叙事报告 - 攻击链推理核心输出"""
    alert_id: str
    primary_technique: Optional[MITRETechniqueRef] = None
    secondary_techniques: list[MITRETechniqueRef] = []
    forward_evidence_chain: list[AttackStage] = []
    predicted_next_stages: list[AttackStage] = []
    narrative_text: str = ""
    overall_confidence: float = 0.0
    severity: str = "medium"
    missing_links: list[MissingLinkAnnotation] = []
    attack_timeline: list[AttackTimelineEntry] = []


class CommandSpec(BaseModel):
    """命令规格"""
    type: str  # cli / api / script
    command: str
    parameters: dict = {}
    target_system: str = ""


class PlaybookStep(BaseModel):
    """响应剧本步骤"""
    step_number: int
    action_type: str  # containment / investigation / remediation
    description: str
    technique_addressed: str
    commands: list[CommandSpec] = []
    expected_outcome: str = ""
    rollback_procedure: str = ""
    dependencies: list[int] = []
    risk_level: str = "low"


class SOARPlaybook(BaseModel):
    """SOAR响应剧本"""
    playbook_id: str = ""
    incident_id: str = ""
    technique_combination: list[str] = []
    steps: list[PlaybookStep] = []
    estimated_execution_time: str = ""
    risk_assessment: dict = {}
    requires_approval: bool = True


class AffectedAsset(BaseModel):
    """受影响资产"""
    asset_id: str
    asset_type: str  # host / user / service
    hostname: str
    exposure_level: str  # directly_compromised / indirectly_exposed / at_risk
    techniques_exposed_to: list[str] = []


class RemediationItem(BaseModel):
    """修复建议"""
    priority: int
    action: str
    technique_addressed: str
    estimated_effort: str  # quick_win / medium / major_project
    status: str = "recommended"


class DefenseGap(BaseModel):
    """防御差距"""
    technique_id: str
    technique_name: str
    current_detection: str  # none / partial / adequate
    recommended_rule: str
    priority: str  # critical / high / medium


class IncidentReview(BaseModel):
    """事后溯源报告"""
    incident_id: str
    mermaid_timeline: str = ""
    affected_assets: list[AffectedAsset] = []
    remediation_matrix: list[RemediationItem] = []
    defense_gap_analysis: list[DefenseGap] = []
    executive_summary: str = ""
    lessons_learned: list[str] = []


class AgentResult(BaseModel):
    """Agent统一输出容器"""
    agent_id: str
    output_data: dict = {}
    confidence_score: float = 0.0
    severity: str = "medium"
    reasoning_trace: list[str] = []
    execution_time_ms: int = 0
    llm_tokens_used: int = 0
    status: str = "success"
    error_message: Optional[str] = None


class PipelineRun(BaseModel):
    """流水线执行记录"""
    run_id: str
    alert_id: str
    state: str = "initialized"  # initialized/triaging/enriching/reasoning/responding/reviewing/completed/error
    triage_result: Optional[TriageResult] = None
    threat_card: Optional[ThreatCard] = None
    attack_narrative: Optional[AttackNarrative] = None
    playbook: Optional[SOARPlaybook] = None
    incident_review: Optional[IncidentReview] = None
    started_at: str = ""
    completed_at: str = ""
    error_message: Optional[str] = None


class DashboardStats(BaseModel):
    """仪表板统计"""
    total_alerts: int = 0
    alerts_processed: int = 0
    false_positive_filtered: int = 0
    real_threats_found: int = 0
    avg_mttr_minutes: float = 0.0
    recent_techniques: list[str] = []
    llm_tokens_used: int = 0