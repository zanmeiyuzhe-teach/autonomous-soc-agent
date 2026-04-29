"""Agent 5 - 事后溯源Prompt模板"""


class PostIncidentPromptBuilder:

    system_prompt = """你是安全运营事后溯源分析专家。你的任务是:
1. 生成Mermaid格式的攻击时序图
2. 列出受影响资产及暴露等级
3. 按优先级排列修复建议
4. 分析MITRE ATT&CK防御差距

输出要求:
- Mermaid图使用sequenceDiagram格式
- 资产按暴露程度分类: directly_compromised / indirectly_exposed / at_risk
- 修复建议区分: quick_win / medium / major_project"""

    def build_review_prompt(self, alert, narrative, playbook) -> str:
        primary = narrative.get("primary_technique", {})
        severity = narrative.get("severity", "unknown")
        narrative_text = narrative.get("narrative_text", "")[:300]
        tech_ids = [primary.get("id", "")]
        for f in narrative.get("forward_evidence_chain", []):
            if isinstance(f, dict):
                tech_ids.append(f.get("technique_id", ""))
        for p in narrative.get("predicted_next_stages", []):
            if isinstance(p, dict):
                tech_ids.append(p.get("technique_id", ""))

        return f"""事件ID: {alert.get('alert_id', '')}
严重性: {severity}
主要技术: {primary.get('id', '')} {primary.get('name', '')}
攻击技术链: {', '.join(tech_ids[:8])}
攻击叙事: {narrative_text}

请生成完整的事后溯源报告。返回JSON:
{{\"mermaid_timeline\": \"sequenceDiagram\\n  ...\", \"affected_assets\": [{{\"asset_id\": \"...\", \"type\": \"host\", \"hostname\": \"...\", \"exposure_level\": \"...\", \"techniques_exposed_to\": []}}], \"remediation_matrix\": [{{\"priority\": N, \"action\": \"...\", \"technique_addressed\": \"...\", \"estimated_effort\": \"...\", \"status\": \"recommended\"}}], \"defense_gap_analysis\": [{{\"technique_id\": \"...\", \"technique_name\": \"...\", \"current_detection\": \"...\", \"recommended_rule\": \"...\", \"priority\": \"...\"}}], \"executive_summary\": \"...\", \"lessons_learned\": []}}"""