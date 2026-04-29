"""Agent 4 - 响应剧本Prompt模板"""


class PlaybookPromptBuilder:

    system_prompt = """你是安全运营响应剧本生成专家。你的任务是根据具体攻击技术组合，动态编排SOAR响应剧本。

原则:
- 不是套用静态模板，而是根据具体攻击技术组合定制响应步骤
- 优先级: 阻断(containment) → 调查(investigation) → 修复(remediation)
- 每个步骤必须包含: CLI命令/API调用、预期结果、回滚方案
- 标注每个步骤的业务风险等级"""

    def build_playbook_prompt(self, alert, attack_narrative) -> str:
        primary = attack_narrative.get("primary_technique", {})
        techniques = [primary.get("id", "")]
        for s in attack_narrative.get("secondary_techniques", []):
            if isinstance(s, dict):
                techniques.append(s.get("id", ""))
        for f in attack_narrative.get("forward_evidence_chain", []):
            if isinstance(f, dict):
                techniques.append(f.get("technique_id", ""))
        for p in attack_narrative.get("predicted_next_stages", []):
            if isinstance(p, dict):
                techniques.append(p.get("technique_id", ""))

        tech_list = ", ".join(techniques[:8])
        severity = attack_narrative.get("severity", "unknown")
        narrative = attack_narrative.get("narrative_text", "")[:300]

        return f"""攻击技术组合: {tech_list}
严重性: {severity}
攻击叙事: {narrative}
源主机: {alert.get('source_host', 'N/A')}

请生成动态SOAR响应剧本。返回JSON:
{{\"playbook_id\": \"PB-...\", \"technique_combination\": [...], \"steps\": [{{\"step_number\": N, \"action_type\": \"containment/investigation/remediation\", \"description\": \"...\", \"technique_addressed\": \"TXXXX\", \"commands\": [{{\"type\": \"cli/api/script\", \"command\": \"...\", \"parameters\": {{}}}}], \"expected_outcome\": \"...\", \"rollback_procedure\": \"...\", \"risk_level\": \"low/medium/high\"}}], \"estimated_execution_time\": \"...\", \"risk_assessment\": {{}}}}"""