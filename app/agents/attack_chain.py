"""Agent 3 - 攻击链推理 (Attack Chain Reasoning Agent) — 系统核心创新
基于MITRE ATT&CK框架，执行四步递归因果推理:
1. 告警映射到ATT&CK技术节点
2. 前向追溯(搜索前置行为证据)
3. 后向推演(预测下一步攻击)
4. 合并为Attack Narrative(攻击叙事报告)"""


class AttackChainAgent:
    """攻击链推理Agent - 递归因果推理核心"""

    agent_name = "攻击链推理"
    agent_id = "attack_chain"
    description = "基于MITRE ATT&CK的四步递归因果推理，生成攻击叙事报告"

    def __init__(self, llm_client=None, mitre_data=None, simulated_data=None, config=None):
        self.llm = llm_client
        self.mitre = mitre_data
        self.data = simulated_data
        self.config = config

    def execute(self, input_data: dict) -> dict:
        """执行四步递归攻击链推理"""
        from app.agents.prompts.attack_chain_prompts import AttackChainPromptBuilder

        alert = input_data.get("alert", input_data)
        threat_card = input_data.get("threat_card", {})

        # Mock模式: 直接调用一次LLM获取完整attack_chain响应
        # (mock provider会返回预定义的完整结果)
        if self.llm and self.llm.get_active_provider_name() == "mock":
            # 构造不含分诊关键词的prompt，确保匹配到attack_chain
            prompt = f"攻击链推理 ATT&CK映射 前溯后推 攻击叙事: {alert.get('alert_type', '')} {alert.get('description', '')[:100]}"
            response = self.llm.generate(prompt)
            from app.core.structured_output import StructuredOutputParser
            parser = StructuredOutputParser()
            parsed = parser.parse(response.text)
            if parsed["success"]:
                data = parsed["data"]
                # 标准化字段名
                if "forward_evidence" in data and "forward_evidence_chain" not in data:
                    data["forward_evidence_chain"] = data["forward_evidence"]
                if "predicted_next" in data and "predicted_next_stages" not in data:
                    data["predicted_next_stages"] = data["predicted_next"]
                if "narrative" in data and "narrative_text" not in data:
                    data["narrative_text"] = data["narrative"]
                    del data["narrative"]
                data.setdefault("narrative_text", "")
                data.setdefault("overall_confidence", 0.85)
                data.setdefault("severity", "critical")
                data.setdefault("missing_links", [])
                data.setdefault("attack_timeline", [])
                data.setdefault("primary_technique", {"id": "T1059.001", "name": "PowerShell", "tactic": "execution"})
                data.setdefault("secondary_techniques", [])
                data.setdefault("forward_evidence_chain", [])
                data.setdefault("predicted_next_stages", [])
                return data

        prompt_builder = AttackChainPromptBuilder()

        # 步骤1: ATT&CK技术映射
        mapped_technique = self._step1_map_technique(alert, threat_card, prompt_builder)

        # 步骤2: 前向追溯
        forward_chain = self._step2_forward_trace(mapped_technique, threat_card, prompt_builder)

        # 步骤3: 后向推演
        predicted_stages = self._step3_backward_prediction(mapped_technique, threat_card, prompt_builder)

        # 步骤4: 叙事合成
        narrative = self._step4_synthesize_narrative(
            mapped_technique, forward_chain, predicted_stages, threat_card, prompt_builder
        )

        return narrative

    def _step1_map_technique(self, alert: dict, threat_card: dict, prompt_builder) -> dict:
        """步骤1: 将告警映射到ATT&CK技术"""
        # 先用MITRE数据查询相关技术
        search_results = []
        if self.mitre:
            alert_desc = alert.get("description", "") + " " + alert.get("alert_type", "")
            search_results = self.mitre.search_by_behavior(alert_desc, top_k=10)

        prompt = prompt_builder.build_mapping_prompt(alert, threat_card, search_results)
        response = self.llm.generate(prompt, system_prompt=prompt_builder.system_prompt)

        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        if parsed["success"]:
            mapped = parsed["data"]
            primary = mapped.get("primary_technique", {})
            return {
                "primary_technique": primary,
                "secondary_techniques": mapped.get("secondary_techniques", []),
            }

        # 兜底: 用关键词匹配ATT&CK
        fallback = self._fallback_mapping(alert)
        return {"primary_technique": fallback, "secondary_techniques": []}

    def _fallback_mapping(self, alert: dict) -> dict:
        """关键词兜底映射"""
        alert_type = alert.get("alert_type", "").lower()
        description = alert.get("description", "").lower()

        mapping_rules = {
            "powershell": {"id": "T1059.001", "name": "PowerShell", "tactic": "execution"},
            "credential": {"id": "T1003", "name": "OS Credential Dumping", "tactic": "credential-access"},
            "lateral": {"id": "T1021", "name": "Remote Services", "tactic": "lateral-movement"},
            "injection": {"id": "T1055", "name": "Process Injection", "tactic": "defense-evasion"},
            "phishing": {"id": "T1566.001", "name": "Spearphishing Attachment", "tactic": "initial-access"},
            "brute": {"id": "T1110", "name": "Brute Force", "tactic": "credential-access"},
            "exfiltration": {"id": "T1048", "name": "Exfiltration Over Alternative Protocol", "tactic": "exfiltration"},
            "persistence": {"id": "T1547.001", "name": "Registry Run Keys", "tactic": "persistence"},
        }

        for keyword, technique in mapping_rules.items():
            if keyword in alert_type or keyword in description:
                return technique

        return {"id": "T1059", "name": "Command and Scripting Interpreter", "tactic": "execution"}

    def _step2_forward_trace(self, mapped_technique: dict, threat_card: dict, prompt_builder) -> list:
        """步骤2: 前向追溯 - 搜索前置行为"""
        primary_id = mapped_technique.get("primary_technique", {}).get("id", "T1059")

        # 从MITRE数据获取前置技术
        prerequisites = []
        if self.mitre:
            prerequisites = self.mitre.get_prerequisites(primary_id)

        prompt = prompt_builder.build_forward_trace_prompt(primary_id, prerequisites, threat_card)
        response = self.llm.generate(prompt, system_prompt=prompt_builder.system_prompt)

        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        if parsed["success"]:
            return parsed["data"].get("forward_evidence", [])

        return [{"technique_id": primary_id, "confidence": 0.5, "evidence": "LLM解析失败", "is_predicted": False}]

    def _step3_backward_prediction(self, mapped_technique: dict, threat_card: dict, prompt_builder) -> list:
        """步骤3: 后向推演 - 预测下一步攻击"""
        primary_id = mapped_technique.get("primary_technique", {}).get("id", "T1059")

        # 从MITRE数据获取后续技术
        next_stages = []
        if self.mitre:
            next_stages = self.mitre.get_next_stages(primary_id)

        prompt = prompt_builder.build_backward_prediction_prompt(primary_id, next_stages, threat_card)
        response = self.llm.generate(prompt, system_prompt=prompt_builder.system_prompt)

        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        if parsed["success"]:
            return parsed["data"].get("predicted_next_stages", [])

        return [{"technique_id": "unknown", "confidence": 0.3, "is_predicted": True}]

    def _step4_synthesize_narrative(self, mapped, forward, predicted, threat_card, prompt_builder) -> dict:
        """步骤4: 叙事合成 - 合并为完整攻击叙事"""
        primary = mapped.get("primary_technique", {})

        prompt = prompt_builder.build_narrative_prompt(primary, forward, predicted, threat_card)
        response = self.llm.generate(prompt, system_prompt=prompt_builder.system_prompt)

        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        if parsed["success"]:
            narrative = parsed["data"]
            narrative["primary_technique"] = primary
            narrative["forward_evidence_chain"] = forward
            narrative["predicted_next_stages"] = predicted
            # 确保核心字段存在，但不覆盖已有值
            if "narrative" in narrative and "narrative_text" not in narrative:
                narrative["narrative_text"] = narrative["narrative"]
                del narrative["narrative"]
            if "narrative_text" not in narrative:
                narrative["narrative_text"] = ""
            if "overall_confidence" not in narrative:
                narrative["overall_confidence"] = 0.7
            if "severity" not in narrative:
                narrative["severity"] = "high"
            narrative.setdefault("missing_links", [])
            narrative.setdefault("attack_timeline", [])
            return narrative

        # 兜底叙事
        return {
            "primary_technique": primary,
            "secondary_techniques": mapped.get("secondary_techniques", []),
            "forward_evidence_chain": forward,
            "predicted_next_stages": predicted,
            "narrative_text": f"攻击链推理完成: 主要技术{primary.get('id', '')}，发现{len(forward)}个前溯证据，预测{len(predicted)}个后续阶段",
            "overall_confidence": 0.5,
            "severity": "medium",
            "missing_links": [],
            "attack_timeline": [],
        }