"""Agent 5 - 事后溯源 (Post-Incident Review Agent)
生成Mermaid攻击时序图、受影响资产清单、修复建议优先级矩阵、ATT&CK防御差距分析"""


class PostIncidentAgent:
    """事后溯源Agent"""

    agent_name = "事后溯源"
    agent_id = "post_incident"
    description = "生成Mermaid时序图、资产清单、修复矩阵、防御差距分析"

    def __init__(self, llm_client=None, mitre_data=None, simulated_data=None, config=None):
        self.llm = llm_client
        self.mitre = mitre_data
        self.data = simulated_data
        self.config = config

    def execute(self, input_data: dict) -> dict:
        """执行事后溯源"""
        from app.agents.prompts.post_incident_prompts import PostIncidentPromptBuilder

        alert = input_data.get("alert", input_data)
        attack_narrative = input_data.get("attack_narrative", {})
        playbook = input_data.get("playbook", {})

        prompt_builder = PostIncidentPromptBuilder()
        prompt = prompt_builder.build_review_prompt(alert, attack_narrative, playbook)
        response = self.llm.generate(prompt, system_prompt=prompt_builder.system_prompt)

        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        if parsed["success"]:
            result = parsed["data"]
            result["incident_id"] = alert.get("alert_id", "")
            # 增强Mermaid图(用mermaid_builder辅助)
            from app.utils.mermaid_builder import build_attack_chain_flowchart
            stages = attack_narrative.get("forward_evidence_chain", []) + attack_narrative.get("predicted_next_stages", [])
            if not result.get("mermaid_timeline"):
                result["mermaid_timeline"] = build_attack_chain_flowchart(stages)
            return result

        # 兜底: 自动生成基础报告
        return self._generate_basic_review(alert, attack_narrative, playbook)

    def execute_light(self, input_data: dict) -> dict:
        """轻量事后审查(用于误报/噪声告警)"""
        alert = input_data.get("alert", input_data) if "alert" in input_data else input_data
        triage = input_data.get("triage_result", {})

        return {
            "incident_id": alert.get("alert_id", ""),
            "mermaid_timeline": "",
            "affected_assets": [],
            "remediation_matrix": [],
            "defense_gap_analysis": [],
            "executive_summary": f"告警 {alert.get('alert_id', '')} 经分诊判定为 {triage.get('classification', 'noise')}，无需深度分析。",
            "lessons_learned": [f"该告警类型({alert.get('alert_type', '')})在类似主机角色({alert.get('source_host_role', '')})上属于常见噪声"],
        }

    def _generate_basic_review(self, alert, narrative, playbook) -> dict:
        from app.utils.mermaid_builder import build_attack_chain_flowchart
        stages = narrative.get("forward_evidence_chain", []) + narrative.get("predicted_next_stages", [])
        return {
            "incident_id": alert.get("alert_id", ""),
            "mermaid_timeline": build_attack_chain_flowchart(stages),
            "affected_assets": [{"asset_id": alert.get("source_host", ""), "type": "host", "hostname": alert.get("source_host", ""),
                                  "exposure_level": "directly_compromised", "techniques_exposed_to": [narrative.get("primary_technique", {}).get("id", "")]}],
            "remediation_matrix": [{"priority": 1, "action": "隔离受影响主机", "technique_addressed": "all", "estimated_effort": "quick_win", "status": "recommended"}],
            "defense_gap_analysis": [{"technique_id": narrative.get("primary_technique", {}).get("id", ""),
                                      "technique_name": narrative.get("primary_technique", {}).get("name", ""),
                                      "current_detection": "partial", "recommended_rule": "建议添加相关检测规则", "priority": "high"}],
            "executive_summary": f"安全事件 {alert.get('alert_id', '')} 已完成事后溯源分析。",
            "lessons_learned": ["建议加强相关技术检测能力"],
        }