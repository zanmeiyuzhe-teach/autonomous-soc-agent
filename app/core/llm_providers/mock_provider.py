"""Mock LLM提供商 - 无需API Key，内置预定义响应"""
import json
import logging

logger = logging.getLogger(__name__)

# 每个Agent的Mock响应映射
MOCK_RESPONSES = {
    # Agent 1: 告警分诊
    "triage_cobalt_strike": {
        "classification": "real_attack_signal",
        "confidence_score": 0.92,
        "priority": "critical",
        "cot_reasoning": [
            "步骤1: 告警描述显示主机WS-DEV-042执行了PowerShell编码命令，这是常见的攻击初始执行手段。",
            "步骤2: 查看上下文：该主机在过去24小时仅触发3条相关告警，不属于开发组高频脚本测试行为。",
            "步骤3: 编码命令通常用于规避检测，结合Cobalt Strike Beacon特征，判定为真实攻击信号。",
            "步骤4: 建议立即进入深度分析流程。"
        ],
        "context_factors": {
            "host_role": "developer_workstation",
            "alert_volume_24h": 3,
            "pattern_analysis": "非日常脚本行为，编码执行规避检测"
        },
        "recommended_next_agent": "context_enrichment"
    },
    "triage_gold_dragon": {
        "classification": "real_attack_signal",
        "confidence_score": 0.88,
        "priority": "critical",
        "cot_reasoning": [
            "步骤1: FIN-SRV-015服务器出现凭据访问告警，来源IP不属于内部网络。",
            "步骤2: 服务器角色为财务系统，不应有异常来源的认证请求。",
            "步骤3: 多次失败登录后成功认证，符合APT暴力破解+凭据窃取模式。",
            "步骤4: 判定为真实攻击信号，需要立即深度分析。"
        ],
        "context_factors": {
            "host_role": "financial_server",
            "alert_volume_24h": 5,
            "pattern_analysis": "异常来源IP+暴力破解+凭据窃取"
        },
        "recommended_next_agent": "context_enrichment"
    },
    "triage_dev_noise": {
        "classification": "scanner_false_positive",
        "confidence_score": 0.95,
        "priority": "low",
        "cot_reasoning": [
            "步骤1: 主机WS-DEV-018在24小时内触发47条PowerShell告警。",
            "步骤2: 该主机属于开发组Alpha，日常工作包含大量脚本测试和自动化部署。",
            "步骤3: 告警模式显示周期性触发(每天9:00-18:00工作时间)，与开发工作节奏一致。",
            "步骤4: 判定为开发组正常行为产生的噪声告警，无需深度分析。"
        ],
        "context_factors": {
            "host_role": "developer_workstation",
            "alert_volume_24h": 47,
            "pattern_analysis": "周期性工作时间触发，与开发行为一致"
        },
        "recommended_next_agent": "post_incident"
    },

    # Agent 2: 上下文富化
    "enrichment": {
        "edr_summary": "发现可疑进程树：powershell.exe(cmd.exe父进程)→svchost.exe，PowerShell进程hash与已知Cobalt Strike Beacon匹配",
        "threat_intel_summary": "进程hash被VirusTotal标记为Cobalt Strike Beacon(42/55恶意投票)，关联APT组织G0016",
        "ad_summary": "用户dev_user_jzhang为普通开发人员，近期登录行为正常，无异常提权操作",
        "traffic_summary": "主机在告警时间段内有异常外连：c2-server.evil-corp.xyz(185.220.101.23:443)，流量模式符合C2心跳通信",
        "dns_summary": "c2-server.evil-corp.xyz首次解析于2025-04-15，解析IP为已知恶意IP段",
        "risk_indicators": [
            "Cobalt Strike Beacon进程特征",
            "已知APT组织关联hash",
            "C2域名外连通信",
            "DNS解析历史指向恶意IP"
        ],
        "enrichment_summary": "该告警关联完整的APT攻击链证据：Cobalt Strike Beacon进程→C2域名通信→已知恶意IP。综合判定为高危真实入侵。"
    },

    # Agent 3: 攻击链推理
    "attack_chain": {
        "primary_technique": {"id": "T1059.001", "name": "PowerShell", "tactic": "execution"},
        "secondary_techniques": [{"id": "T1003.001", "name": "LSASS Memory", "tactic": "credential-access"}],
        "forward_evidence": [
            {"technique_id": "T1566.001", "name": "Spearphishing Attachment", "tactic": "initial-access", "confidence": 0.75, "evidence": "邮件日志显示该用户3天前收到含宏的钓鱼邮件", "is_predicted": False},
            {"technique_id": "T1059.001", "name": "PowerShell", "tactic": "execution", "confidence": 0.95, "evidence": "EDR记录编码PowerShell执行", "is_predicted": False},
            {"technique_id": "T1055", "name": "Process Injection", "tactic": "defense-evasion", "confidence": 0.80, "evidence": "Beacon进程注入svchost.exe", "is_predicted": False}
        ],
        "predicted_next": [
            {"technique_id": "T1003.001", "name": "LSASS Memory", "tactic": "credential-access", "confidence": 0.85, "evidence": "Mimikatz模块检测", "is_predicted": True},
            {"technique_id": "T1021.002", "name": "SMB Pass-the-Hash", "tactic": "lateral-movement", "confidence": 0.70, "evidence": "无当前证据但为典型后续步骤", "is_predicted": True},
            {"technique_id": "T1547.001", "name": "Registry Run Keys", "tactic": "persistence", "confidence": 0.65, "evidence": "注册表修改待验证", "is_predicted": True}
        ],
        "narrative": "攻击者通过鱼叉钓鱼邮件(T1566.001)初始入侵，利用PowerShell编码执行(T1059.001)部署Cobalt Strike Beacon，通过进程注入(T1055)规避检测。当前已进入凭据窃取阶段(T1003.001)，预测下一步将进行SMB横向移动(T1021.002)和注册表持久化(T1547.001)。整体置信度92%，严重性Critical。",
        "overall_confidence": 0.92,
        "severity": "critical",
        "missing_links": [
            {"technique_id": "T1566.001", "expected": "邮件附件下载记录", "reasoning": "缺少钓鱼邮件的完整下载链路", "risk": "可能存在更多受害者"}
        ]
    },

    # Agent 4: 响应剧本生成
    "playbook": {
        "technique_combination": ["T1059.001", "T1055", "T1003.001", "T1021.002", "T1547.001"],
        "steps": [
            {"step_number": 1, "action_type": "containment", "description": "隔离受感染主机WS-DEV-042", "technique": "T1059.001", "commands": [{"type": "api", "command": "edr.isolate_host", "parameters": {"hostname": "WS-DEV-042"}, "target": "edr"}], "risk_level": "medium", "rollback": "edr.unisolate_host(hostname='WS-DEV-042')"},
            {"step_number": 2, "action_type": "containment", "description": "阻断445端口SMB通信", "technique": "T1021.002", "commands": [{"type": "cli", "command": "netsh advfirewall firewall add rule name=Block_SMB dir=out action=block protocol=tcp localport=445", "target": "firewall"}], "risk_level": "low", "rollback": "删除防火墙规则Block_SMB"},
            {"step_number": 3, "action_type": "investigation", "description": "提取Beacon配置和C2域名", "technique": "T1055", "commands": [{"type": "script", "command": "beacon_extractor.py --process-id 4832 --output beacon_config.json", "target": "edr"}], "risk_level": "low", "rollback": "删除提取的配置文件"},
            {"step_number": 4, "action_type": "containment", "description": "全网搜索相同Beacon特征", "technique": "T1059.001", "commands": [{"type": "api", "command": "edr.search_hash", "parameters": {"hash": "sha256:a1b2c3..."}, "target": "edr"}], "risk_level": "low", "rollback": "无"},
            {"step_number": 5, "action_type": "remediation", "description": "清除注册表持久化键", "technique": "T1547.001", "commands": [{"type": "cli", "command": "reg delete HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run /v BeaconEntry /f", "target": "endpoint"}], "risk_level": "low", "rollback": "恢复注册表键值"}
        ],
        "estimated_time": "15-30分钟",
        "requires_approval": False
    },

    # Agent 5: 事后溯源
    "post_incident": {
        "mermaid_timeline": """sequenceDiagram
    participant A as 攻击者
    participant E as 钓鱼邮件
    participant H as WS-DEV-042
    participant C2 as C2服务器
    participant T as 内网目标
    A->>E: 发送鱼叉钓鱼邮件
    E->>H: 用户打开附件(宏执行)
    H->>H: PowerShell编码执行(T1059.001)
    H->>H: Beacon进程注入(T1055)
    H->>C2: 建立C2心跳通信
    C2->>H: 下达凭据窃取指令
    H->>H: Mimikatz提取凭据(T1003.001)
    H->>T: SMB横向移动(T1021.002)
    H->>H: 注册表持久化(T1547.001)""",
        "affected_assets": [
            {"asset_id": "WS-DEV-042", "type": "host", "hostname": "WS-DEV-042", "exposure": "directly_compromised", "techniques": ["T1059.001", "T1055", "T1003.001", "T1547.001"]},
            {"asset_id": "FIN-SRV-015", "type": "host", "hostname": "FIN-SRV-015", "exposure": "indirectly_exposed", "techniques": ["T1021.002"]}
        ],
        "remediation_matrix": [
            {"priority": 1, "action": "部署Cobalt Strike Beacon检测规则", "technique": "T1059.001", "effort": "quick_win"},
            {"priority": 2, "action": "加强PowerShell编码执行审计策略", "technique": "T1059.001", "effort": "medium"},
            {"priority": 3, "action": "实施SMB认证限制", "technique": "T1021.002", "effort": "major_project"}
        ],
        "defense_gaps": [
            {"technique_id": "T1055", "name": "Process Injection", "current": "none", "recommended": "添加进程注入行为检测规则，监控VirtualAllocEx/CreateRemoteThread", "priority": "critical"},
            {"technique_id": "T1547.001", "name": "Registry Run Keys", "current": "partial", "recommended": "加强注册表Run键变更监控", "priority": "high"}
        ],
        "executive_summary": "本次事件为APT组织利用鱼叉钓鱼攻击入侵开发人员工作站，通过Cobalt Strike Beacon进行凭据窃取和横向移动。攻击链从初始访问到持久化完整，当前EDR对进程注入检测能力不足。",
        "lessons_learned": [
            "EDR缺少进程注入(T1055)检测规则，建议立即添加",
            "开发人员工作站应加强钓鱼邮件过滤",
            "SMB认证需要限制以阻止横向移动"
        ]
    }
}


class MockProvider:
    """Mock LLM提供商 - 返回预定义响应用于Demo"""

    def __init__(self):
        self.name = "mock"
        self._response_index = {}

    def generate(self, prompt: str, system_prompt: str = "",
                 max_tokens: int = 2000, temperature: float = 0.3):
        """根据prompt关键词匹配预定义响应"""
        import time
        time.sleep(0.1)  # 模拟延迟

        # 匹配策略
        response_text = self._match_response(prompt)
        tokens = len(response_text) // 4  # 粗略token估算

        from app.core.llm_client import LLMResponse
        return LLMResponse(
            text=response_text,
            tokens_used=tokens,
            model="mock-v1",
            provider="mock"
        )

    def _match_response(self, prompt: str) -> str:
        """匹配prompt内容返回最合适的Mock响应"""
        import json

        prompt_lower = prompt.lower()

        # 告警分诊
        if "分诊" in prompt or "triage" in prompt_lower or "分类" in prompt or "告警研判" in prompt:
            if "cobalt" in prompt_lower or "beacon" in prompt_lower or "WS-DEV-042" in prompt:
                return json.dumps(MOCK_RESPONSES["triage_cobalt_strike"], ensure_ascii=False)
            elif "gold" in prompt_lower or "dragon" in prompt_lower or "FIN-SRV-015" in prompt:
                return json.dumps(MOCK_RESPONSES["triage_gold_dragon"], ensure_ascii=False)
            elif "dev" in prompt_lower or "开发组" in prompt or "噪声" in prompt or "WS-DEV-018" in prompt:
                return json.dumps(MOCK_RESPONSES["triage_dev_noise"], ensure_ascii=False)
            # 默认分诊响应
            return json.dumps(MOCK_RESPONSES["triage_cobalt_strike"], ensure_ascii=False)

        # 上下文富化
        if "富化" in prompt or "enrichment" in prompt_lower or "threat card" in prompt_lower:
            return json.dumps(MOCK_RESPONSES["enrichment"], ensure_ascii=False)

        # 攻击链推理
        if "攻击链" in prompt or "attack chain" in prompt_lower or "att&ck" in prompt_lower or "推理" in prompt:
            return json.dumps(MOCK_RESPONSES["attack_chain"], ensure_ascii=False)

        # 响应剧本
        if "剧本" in prompt or "playbook" in prompt_lower or "响应" in prompt:
            return json.dumps(MOCK_RESPONSES["playbook"], ensure_ascii=False)

        # 事后溯源
        if "溯源" in prompt or "post-incident" in prompt_lower or "事后" in prompt:
            return json.dumps(MOCK_RESPONSES["post_incident"], ensure_ascii=False)

        # 默认响应
        return json.dumps({"result": "mock_response", "note": "无法匹配具体Agent，返回默认Mock响应"}, ensure_ascii=False)