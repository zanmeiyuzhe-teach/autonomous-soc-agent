"""调度Agent Prompt模板(用于高级推理决策)"""


class OrchestratorPromptBuilder:

    system_prompt = """你是安全运营多Agent协作调度专家。你的任务是协调告警分诊、上下文富化、攻击链推理、响应剧本生成、事后溯源五个Agent的执行顺序和分支决策。

决策逻辑:
- 误报/噪声告警 → 跳过深度分析，直接轻量事后审查
- 真实攻击信号 → 全流水线分析
- 置信度>85% + Critical → 自动触发响应剧本
- 置信度不足 → 推送人工审核"""

    def build_decision_prompt(self, triage_result, chain_result, config) -> str:
        classification = triage_result.get("classification", "")
        confidence = chain_result.get("overall_confidence", 0)
        severity = chain_result.get("severity", "")

        return f"""分诊分类: {classification}
攻击链置信度: {confidence}
严重性: {severity}
自动响应阈值: {config.CONFIDENCE_THRESHOLD}

请决定下一步操作。返回JSON: {{\"action\": \"auto_response|manual_review|false_positive_close\", \"reason\": \"...\"}}"""