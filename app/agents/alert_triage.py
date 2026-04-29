"""Agent 1 - 告警分诊 (Alert Triage Agent)
接收SIEM原始告警，使用LLM CoT推理进行语义理解和分类"""


class AlertTriageAgent:
    """告警分诊Agent - CoT推理分类"""

    agent_name = "告警分诊"
    agent_id = "alert_triage"
    description = "接收SIEM告警流，用CoT推理区分误报/噪声/真实攻击信号"

    def __init__(self, llm_client=None, mitre_data=None, simulated_data=None, config=None):
        self.llm = llm_client
        self.mitre = mitre_data
        self.data = simulated_data
        self.config = config

    def execute(self, input_data: dict) -> dict:
        """执行告警分诊"""
        from app.agents.prompts.triage_prompts import TriagePromptBuilder

        alert = input_data.get("alert", input_data)

        # 获取告警上下文(主机近期告警历史)
        host_alerts = []
        if self.data:
            host_alerts = self.data.query_siem_alerts({"source_host": alert.get("source_host", "")})

        # 构建CoT推理prompt
        prompt_builder = TriagePromptBuilder()
        prompt = prompt_builder.build_triage_prompt(alert, host_alerts[:5])
        system_prompt = prompt_builder.system_prompt

        # 调用LLM
        response = self.llm.generate(prompt, system_prompt=system_prompt)

        # 解析结果
        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        if parsed["success"]:
            result = parsed["data"]
            result["alert_id"] = alert.get("alert_id", "")
            return result

        # 解析失败时返回兜底结果
        return {
            "alert_id": alert.get("alert_id", ""),
            "classification": "needs_deep_analysis",
            "confidence_score": 0.5,
            "priority": alert.get("severity", "medium"),
            "cot_reasoning": ["LLM输出解析失败，需要人工审核"],
            "context_factors": {},
            "recommended_next_agent": "context_enrichment",
        }

    def validate_input(self, input_data: dict) -> dict:
        if not isinstance(input_data, dict):
            raise ValueError("告警分诊需要dict类型输入")
        return input_data

    def process(self, validated_input: dict) -> dict:
        return self.execute(validated_input)