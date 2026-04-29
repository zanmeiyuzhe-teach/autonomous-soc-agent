"""Agent 2 - 上下文富化 (Context Enrichment Agent)
对需深入分析的告警，自动跨系统拉取关联数据，汇聚为威胁证据卡片"""


class ContextEnrichmentAgent:
    """上下文富化Agent - 多跳查询链汇聚威胁卡片"""

    agent_name = "上下文富化"
    agent_id = "context_enrichment"
    description = "跨系统拉取EDR/威胁情报/AD/DNS数据，汇聚为Threat Card"

    def __init__(self, llm_client=None, mitre_data=None, simulated_data=None, config=None):
        self.llm = llm_client
        self.mitre = mitre_data
        self.data = simulated_data
        self.config = config

    def execute(self, input_data: dict) -> dict:
        """执行上下文富化"""
        from app.agents.prompts.enrichment_prompts import EnrichmentPromptBuilder

        alert = input_data.get("alert", input_data)
        triage_result = input_data.get("triage_result", {})

        # 并行查询多个外部系统
        enrichment_data = self._fetch_cross_system_data(alert)

        # LLM生成富化摘要
        prompt_builder = EnrichmentPromptBuilder()
        prompt = prompt_builder.build_enrichment_prompt(alert, enrichment_data)
        response = self.llm.generate(prompt, system_prompt=prompt_builder.system_prompt)

        from app.core.structured_output import StructuredOutputParser
        parser = StructuredOutputParser()
        parsed = parser.parse(response.text)

        # 合并原始数据+LLM摘要
        result = {
            "alert_id": alert.get("alert_id", ""),
            "edr_data": enrichment_data.get("edr", {}),
            "threat_intel_matches": enrichment_data.get("threat_intel", []),
            "ad_user_context": enrichment_data.get("ad", {}),
            "traffic_connections": enrichment_data.get("traffic", []),
            "dns_history": enrichment_data.get("dns", []),
            "risk_indicators": enrichment_data.get("risk_indicators", []),
            "data_sources_queried": enrichment_data.get("sources_queried", []),
        }

        if parsed["success"]:
            result["enrichment_summary"] = parsed["data"].get("enrichment_summary", "")
            result["risk_indicators"] = parsed["data"].get("risk_indicators", result.get("risk_indicators", []))
        else:
            result["enrichment_summary"] = "LLM摘要生成失败，请参考原始富化数据"

        return result

    def _fetch_cross_system_data(self, alert: dict) -> dict:
        """并行跨系统数据查询"""
        import concurrent.futures
        import re

        hostname = alert.get("source_host", "")
        username = ""
        domains = []

        description = alert.get("description", "")
        user_match = re.search(r'用户[：:](\S+)', description)
        if user_match:
            username = user_match.group(1)
        domain_matches = re.findall(r'([\w.-]+\.\w{3,10})', description)
        domains.extend(domain_matches)

        results = {
            "edr": {}, "threat_intel": [], "ad": {},
            "traffic": [], "dns": [], "risk_indicators": [], "sources_queried": [],
        }

        if not self.data:
            return results

        def fetch_edr():
            data = self.data.get_edr_process_tree(hostname)
            results["edr"] = data
            results["sources_queried"].append("EDR")
            processes = data.get("process_tree", [])
            for proc in processes:
                hash_val = proc.get("hash", "").replace("sha256:", "")
                if hash_val:
                    intel = self.data.lookup_threat_intel(hash_value=hash_val)
                    if intel.get("threat_level") != "unknown":
                        results["threat_intel"].append(intel)
                        results["risk_indicators"].append(f"进程hash匹配威胁情报: {intel.get('threat_level', '')}")
                        results["sources_queried"].append("ThreatIntel")
                user = proc.get("user", "")
                if user and not username:
                    username = user

        def fetch_ad():
            if username:
                ad_ctx = self.data.get_ad_user_context(username)
                results["ad"] = ad_ctx
                results["sources_queried"].append("AD")
                flags = ad_ctx.get("recent_behavior_flags", [])
                if flags and "none" not in flags:
                    for flag in flags:
                        results["risk_indicators"].append(f"AD行为标记: {flag}")

        def fetch_traffic():
            traffic = self.data.get_traffic_connections(hostname)
            results["traffic"] = traffic
            results["sources_queried"].append("TrafficMirror")
            for conn in traffic:
                domain = conn.get("domain", "")
                if domain:
                    domains.append(domain)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(fetch_edr), executor.submit(fetch_ad), executor.submit(fetch_traffic)]
            concurrent.futures.wait(futures)

        # DNS依赖traffic中的域名
        for domain in domains:
            dns = self.data.get_dns_history(domain)
            if dns:
                results["dns"].extend(dns)
                results["sources_queried"].append("DNS")
                intel = self.data.lookup_threat_intel(domain=domain)
                if intel.get("threat_level") in ["critical", "high"]:
                    results["risk_indicators"].append(f"域名 {domain} 解析到恶意IP")
                    results["threat_intel"].append(intel)

        return results