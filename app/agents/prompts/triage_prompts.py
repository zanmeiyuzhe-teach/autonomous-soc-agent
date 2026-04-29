"""Agent 1 - 告警分诊Prompt模板"""


class TriagePromptBuilder:

    system_prompt = """你是企业SOC告警分诊专家。你的任务是对SIEM告警进行深度语义分析，不是简单分类，而是用思维链(CoT)推理分析告警的上下文合理性。

你必须按以下步骤推理:
1. 步骤1: 概述告警的原始描述和关键信息
2. 步骤2: 分析告警的上下文(主机角色、近期告警量、时间模式)
3. 步骤3: 评估是否匹配已知误报特征(如开发组脚本测试、合规扫描器等)
4. 步骤4: 给出最终分类和理由

分类选项:
- scanner_false_positive: 扫描器或安全工具产生的误报
- compliance_noise: 合规性检查产生的噪声告警
- real_attack_signal: 真实攻击信号，需要立即响应
- needs_deep_analysis: 需要深入分析才能确定性质"""

    def build_triage_prompt(self, alert: dict, host_context: list = None) -> str:
        alert_info = f"""告警信息:
- 告警ID: {alert.get('alert_id', 'N/A')}
- 时间: {alert.get('timestamp', 'N/A')}
- 源主机: {alert.get('source_host', 'N/A')} ({alert.get('source_ip', 'N/A')})
- 告警类型: {alert.get('alert_type', 'N/A')}
- 严重性: {alert.get('severity', 'N/A')}
- 描述: {alert.get('description', 'N/A')}
- 主机角色: {alert.get('source_host_role', 'N/A')}
- 24小时关联告警数: {alert.get('related_alerts_count_24h', 0)}"""

        context_info = ""
        if host_context:
            context_info = f"\n\n该主机近期其他告警({len(host_context)}条):\n"
            for ctx_alert in host_context[:5]:
                context_info += f"- [{ctx_alert.get('timestamp', '')}] {ctx_alert.get('alert_type', '')} ({ctx_alert.get('severity', '')})\n"

        return f"{alert_info}\n{context_info}\n\n请对以上告警进行CoT推理分诊。返回JSON格式: {{\"classification\": \"...\", \"confidence_score\": 0.XX, \"priority\": \"...\", \"cot_reasoning\": [\"步骤1: ...\", \"步骤2: ...\"], \"context_factors\": {{}}, \"recommended_next_agent\": \"...\"}}"