"""Agent 2 - 上下文富化Prompt模板"""


class EnrichmentPromptBuilder:

    system_prompt = """你是安全运营上下文富化专家。你的任务是分析来自多个安全系统的数据，生成统一的威胁证据摘要。

你需要:
1. 分析每个数据源的关键发现
2. 识别数据之间的关联(如进程hash与威胁情报匹配、C2域名与流量外连关联)
3. 评估整体风险等级
4. 生成结构化的风险指标列表"""

    def build_enrichment_prompt(self, alert: dict, enrichment_data: dict) -> str:
        edr = enrichment_data.get("edr", {})
        threat_intel = enrichment_data.get("threat_intel", [])
        ad = enrichment_data.get("ad", {})
        traffic = enrichment_data.get("traffic", [])
        dns = enrichment_data.get("dns", [])

        edr_summary = f"进程树: {len(edr.get('process_tree', []))}个进程" if edr else "无EDR数据"
        ti_summary = f"威胁情报匹配: {len(threat_intel)}条结果" if threat_intel else "无威胁情报匹配"
        ad_summary = f"用户: {ad.get('display_name', 'N/A')}, 角色: {ad.get('role', 'N/A')}, 权限: {ad.get('privilege_level', 'N/A')}" if ad else "无AD数据"
        traffic_summary = f"外连记录: {len(traffic)}条连接" if traffic else "无流量数据"
        dns_summary = f"DNS记录: {len(dns)}条" if dns else "无DNS数据"

        return f"""告警ID: {alert.get('alert_id', 'N/A')}
源主机: {alert.get('source_host', 'N/A')}
告警类型: {alert.get('alert_type', 'N/A')}

上下文富化数据:
- {edr_summary}
- {ti_summary}
- {ad_summary}
- {traffic_summary}
- {dns_summary}

请生成威胁证据摘要。返回JSON: {{\"enrichment_summary\": \"...\", \"risk_indicators\": [\"...\"]}}"""