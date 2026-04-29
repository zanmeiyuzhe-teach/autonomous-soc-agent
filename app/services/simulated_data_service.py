"""自主安全运营多智能体系统 - 模拟数据服务"""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class SimulatedDataService:
    """提供所有外部系统的模拟数据，实现与真实连接器相同的接口"""

    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.siem_alerts = self._load_json("siem_alerts.json", [])
        self.edr_data = self._load_json("edr_data.json", {})
        self.threat_intel = self._load_json("threat_intel.json", {})
        self.ad_domain = self._load_json("ad_domain.json", {})
        self.dns_history = self._load_json("dns_history.json", {})
        self.traffic_mirror = self._load_json("traffic_mirror.json", {})
        self.incident_cases = self._load_json("incident_cases.json", {})

    def _load_json(self, filename: str, default):
        filepath = self.data_dir / filename
        if not filepath.exists():
            logger.warning(f"模拟数据文件不存在: {filepath}")
            return default
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def query_siem_alerts(self, filters: dict = None) -> list:
        """查询SIEM告警"""
        if not filters:
            return self.siem_alerts
        results = self.siem_alerts
        if "source_host" in filters:
            results = [a for a in results if a.get("source_host") == filters["source_host"]]
        if "severity" in filters:
            results = [a for a in results if a.get("severity") == filters["severity"]]
        if "alert_type" in filters:
            results = [a for a in results if a.get("alert_type") == filters["alert_type"]]
        return results

    def get_alert_by_id(self, alert_id: str) -> dict:
        """按ID获取告警"""
        for alert in self.siem_alerts:
            if alert.get("alert_id") == alert_id:
                return alert
        return {}

    def get_edr_process_tree(self, hostname: str) -> dict:
        """获取EDR进程树"""
        return self.edr_data.get(hostname, {"process_tree": [], "network_connections": []})

    def lookup_threat_intel(self, hash_value: str = None, domain: str = None) -> dict:
        """查询威胁情报"""
        if hash_value:
            for key, val in self.threat_intel.items():
                if key.startswith("sha256:") and hash_value in key:
                    return val
        if domain:
            for key, val in self.threat_intel.items():
                if key.startswith("domain:") and domain in key:
                    return val
        return {"threat_level": "unknown", "tags": [], "description": "未找到匹配的威胁情报"}

    def get_ad_user_context(self, username: str) -> dict:
        """获取AD域用户上下文"""
        return self.ad_domain.get(username, {"display_name": username, "role": "unknown", "privilege_level": "unknown", "recent_behavior_flags": []})

    def get_dns_history(self, domain: str) -> list:
        """获取DNS解析历史"""
        return self.dns_history.get(domain, [])

    def get_traffic_connections(self, hostname: str, time_range: dict = None) -> list:
        """获取流量镜像数据"""
        host_data = self.traffic_mirror.get(hostname, [])
        if time_range:
            start = time_range.get("start", "")
            end = time_range.get("end", "")
            if start and end:
                host_data = [c for c in host_data if c.get("timestamp", "") >= start and c.get("timestamp", "") <= end]
        return host_data

    def get_demo_scenario(self, scenario_id: str) -> dict:
        """获取完整Demo场景"""
        return self.incident_cases.get(scenario_id, {})

    def get_all_scenarios(self) -> dict:
        """获取所有Demo场景"""
        return self.incident_cases