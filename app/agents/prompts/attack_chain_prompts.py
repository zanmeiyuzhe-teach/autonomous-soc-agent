"""Agent 3 - 攻击链推理Prompt模板"""


class AttackChainPromptBuilder:

    system_prompt = """你是网络安全攻击链推理专家，精通MITRE ATT&CK框架。你的任务是执行四步递归因果推理:

1. 将告警映射到ATT&CK战术/技术矩阵
2. 前向追溯: 搜索攻击前置行为的证据
3. 后向推演: 预测攻击者下一步可能的行动
4. 合成为完整的攻击叙事报告

推理要求:
- 每个阶段必须标注置信度(0-1)和证据来源
- 缺失环节必须明确标注(说明为什么缺失及风险)
- 叙事必须按时间线组织，标注每个阶段的关键事件"""

    def build_mapping_prompt(self, alert, threat_card, search_results) -> str:
        alert_info = f"告警: {alert.get('alert_type', '')} - {alert.get('description', '')[:200]}"
        ti_info = f"威胁情报: {len(search_results)}个候选技术"
        candidates = ""
        for tech in search_results[:10]:
            candidates += f"- {tech.get('id', '')} {tech.get('name', '')} ({tech.get('tactic', '')})\n"

        return f"""{alert_info}
{ti_info}
候选ATT&CK技术:
{candidates}

请将此告警映射到最匹配的ATT&CK技术。返回JSON: {{\"primary_technique\": {{\"id\": \"TXXXX\", \"name\": \"...\", \"tactic\": \"...\"}}, \"secondary_techniques\": []}}"""

    def build_forward_trace_prompt(self, technique_id, prerequisites, threat_card) -> str:
        prereq_list = ""
        for p in prerequisites:
            prereq_list += f"- {p.get('id', '')} {p.get('name', '')}\n"

        return f"""当前技术: {technique_id}
典型前置技术:
{prereq_list}

请在近7天日志数据中搜索这些前置行为的证据。返回JSON: {{\"forward_evidence\": [{{\"technique_id\": \"...\", \"technique_name\": \"...\", \"tactic\": \"...\", \"confidence\": 0.XX, \"evidence\": \"...\", \"is_predicted\": false}}]}}"""

    def build_backward_prediction_prompt(self, technique_id, next_stages, threat_card) -> str:
        next_list = ""
        for n in next_stages:
            next_list += f"- {n.get('id', '')} {n.get('name', '')}\n"

        return f"""当前技术: {technique_id}
攻击者下一步典型行为:
{next_list}

请预测攻击者接下来可能采取的行动，检查当前证据中是否已有早期指标。返回JSON: {{\"predicted_next_stages\": [{{\"technique_id\": \"...\", \"technique_name\": \"...\", \"tactic\": \"...\", \"confidence\": 0.XX, \"evidence\": \"...\", \"is_predicted\": true}}]}}"""

    def build_narrative_prompt(self, primary, forward, predicted, threat_card) -> str:
        forward_count = len(forward)
        predicted_count = len(predicted)

        return f"""主要技术: {primary.get('id', '')} {primary.get('name', '')}
前溯证据: {forward_count}个阶段
后推预测: {predicted_count}个阶段

请将以上信息合成为完整的攻击叙事报告。返回JSON:
{{\"narrative_text\": \"完整叙事描述...\", \"overall_confidence\": 0.XX, \"severity\": \"low/medium/high/critical\", \"missing_links\": [{{\"technique_id\": \"...\", \"expected_evidence_type\": \"...\", \"reasoning\": \"...\", \"risk_if_missing\": \"...\"}}], \"attack_timeline\": [{{\"timestamp\": \"...\", \"technique_id\": \"...\", \"description\": \"...\", \"confidence\": 0.XX}}]}}"""