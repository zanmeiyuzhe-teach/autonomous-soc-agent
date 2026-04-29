"""Agent 4 - 响应剧本生成 (Response Playbook Generator)
根据攻击叙事动态生成SOAR剧本，非静态模板"""


class PlaybookGeneratorAgent:
    """响应剧本生成Agent"""

    agent_name = "响应剧本生成"
    agent_id = "playbook_generator"
    description = "根据攻击技术组合动态编排SOAR响应剧本"

    def __init__(self, llm_client=None, mitre_data=None, simulated_data=None, config=None):
        self.llm = llm_client
        self.mitre = mitre_data
        self.data = simulated_data
        self.config = config

    def execute(self, input_data: dict) -> dict:
        from app.agents.prompts.playbook_prompts import PlaybookPromptBuilder

        alert = input_data.get("alert", input_data)
        attack_narrative = input_data.get("attack_narrative", {})

        prompt_builder = PlaybookPromptBuilder()
        prompt = prompt_builder.build_playbook_prompt(alert, attack_narrative)
        response = self.llm.generate(prompt, system_prompt=prompt_builder.system_prompt)

        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        if parsed["success"]:
            result = parsed["data"]
            result["incident_id"] = alert.get("alert_id", "")
            # 确定是否需要人工审批
            severity = attack_narrative.get("severity", "medium")
            confidence = attack_narrative.get("overall_confidence", 0)
            threshold = float(self.config.CONFIDENCE_THRESHOLD) if self.config else 0.85
            result["requires_approval"] = confidence < threshold or severity != "critical"
            return result

        # 兜底: 返回基础隔离剧本
        return self._generate_basic_playbook(alert, attack_narrative)

    def _generate_basic_playbook(self, alert: dict, narrative: dict) -> dict:
        hostname = alert.get("source_host", "unknown")
        return {
            "playbook_id": f"PB-{alert.get('alert_id', 'unknown')}",
            "incident_id": alert.get("alert_id", ""),
            "technique_combination": [narrative.get("primary_technique", {}).get("id", "unknown")],
            "steps": [
                {"step_number": 1, "action_type": "containment", "description": f"隔离主机 {hostname}",
                 "technique_addressed": "all", "commands": [{"type": "api", "command": "edr.isolate_host", "parameters": {"hostname": hostname}}],
                 "risk_level": "medium", "rollback": "解除隔离"},
                {"step_number": 2, "action_type": "investigation", "description": "提取恶意进程信息",
                 "technique_addressed": narrative.get("primary_technique", {}).get("id", ""), "commands": [{"type": "script", "command": "extract_malware_info.py"}],
                 "risk_level": "low", "rollback": "删除提取文件"},
            ],
            "estimated_execution_time": "10-20分钟",
            "risk_assessment": {"business_impact": "medium"},
            "requires_approval": True,
        }