"""Agent 6 - 多Agent协作调度 (Orchestrator Agent)
管理五个Agent的并行/串行执行，实现置信度分支逻辑:
- 噪声/误报 → 轻量事后审查 → 结束
- 需深入分析 → 富化 → 攻击链推理 → 置信度>85%+Critical → 自动响应
- 置信度不足 → 推送通知等待人工审核"""


import time
import logging
from app.agents.alert_triage import AlertTriageAgent
from app.agents.context_enrichment import ContextEnrichmentAgent
from app.agents.attack_chain import AttackChainAgent
from app.agents.playbook_generator import PlaybookGeneratorAgent
from app.agents.post_incident import PostIncidentAgent
from app.core.notification import NotificationService

logger = logging.getLogger("orchestrator")


class OrchestratorAgent:
    """多Agent协作调度器"""

    agent_name = "协作调度"
    agent_id = "orchestrator"
    description = "管理五层Agent流水线，置信度分支决策"

    def __init__(self, llm_client=None, mitre_data=None, simulated_data=None, config=None):
        self.llm = llm_client
        self.mitre = mitre_data
        self.data = simulated_data
        self.config = config

        # 初始化子Agent
        self.alert_triage = AlertTriageAgent(llm_client, mitre_data, simulated_data, config)
        self.context_enrichment = ContextEnrichmentAgent(llm_client, mitre_data, simulated_data, config)
        self.attack_chain = AttackChainAgent(llm_client, mitre_data, simulated_data, config)
        self.playbook_generator = PlaybookGeneratorAgent(llm_client, mitre_data, simulated_data, config)
        self.post_incident = PostIncidentAgent(llm_client, mitre_data, simulated_data, config)

        # 通知服务
        self.notification = NotificationService(config) if config else None

    def execute_full_pipeline(self, alert: dict) -> dict:
        """执行完整流水线"""
        start_time = time.time()
        run_id = f"RUN-{alert.get('alert_id', 'unknown')}-{int(time.time())}"

        pipeline_result = {
            "run_id": run_id,
            "alert_id": alert.get("alert_id", ""),
            "state": "initialized",
            "alert": alert,
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

        try:
            # 步骤1: 告警分诊
            pipeline_result["state"] = "triaging"
            triage_result = self.alert_triage.execute({"alert": alert})
            pipeline_result["triage_result"] = triage_result
            classification = triage_result.get("classification", "needs_deep_analysis")

            # 分支1: 误报/噪声 → 轻量事后审查
            if classification in ["scanner_false_positive", "compliance_noise"]:
                pipeline_result["state"] = "reviewing"
                review = self.post_incident.execute_light({
                    "alert": alert,
                    "triage_result": triage_result,
                })
                pipeline_result["incident_review"] = review
                pipeline_result["state"] = "completed"
                pipeline_result["completed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ")
                pipeline_result["pipeline_type"] = "false_positive_path"
                pipeline_result["execution_time_ms"] = int((time.time() - start_time) * 1000)
                return pipeline_result

            # 步骤2: 上下文富化
            pipeline_result["state"] = "enriching"
            enrichment_result = self.context_enrichment.execute({
                "alert": alert,
                "triage_result": triage_result,
            })
            pipeline_result["threat_card"] = enrichment_result

            # 步骤3: 攻击链推理
            pipeline_result["state"] = "reasoning"
            chain_result = self.attack_chain.execute({
                "alert": alert,
                "threat_card": enrichment_result,
            })
            pipeline_result["attack_narrative"] = chain_result

            # 分支2: 置信度>85% + Critical → 自动响应
            confidence = chain_result.get("overall_confidence", 0)
            severity = chain_result.get("severity", "medium")
            threshold = float(self.config.CONFIDENCE_THRESHOLD) if self.config else 0.85

            pipeline_result["state"] = "responding"
            playbook_result = self.playbook_generator.execute({
                "alert": alert,
                "attack_narrative": chain_result,
            })
            pipeline_result["playbook"] = playbook_result

            if confidence > threshold and severity == "critical":
                # 自动响应路径
                pipeline_result["pipeline_type"] = "auto_response_path"
                pipeline_result["requires_approval"] = False
                if self.notification:
                    self.notification.send_approval_request(playbook_result, chain_result)
            else:
                # 人工审核路径
                pipeline_result["pipeline_type"] = "manual_review_path"
                pipeline_result["requires_approval"] = True
                playbook_result["requires_approval"] = True
                if self.notification:
                    self.notification.send_review_request(chain_result, enrichment_result)

            # 步骤5: 事后溯源
            pipeline_result["state"] = "reviewing"
            review = self.post_incident.execute({
                "alert": alert,
                "attack_narrative": chain_result,
                "playbook": playbook_result,
            })
            pipeline_result["incident_review"] = review

            pipeline_result["state"] = "completed"
            pipeline_result["completed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ")
            pipeline_result["execution_time_ms"] = int((time.time() - start_time) * 1000)
            return pipeline_result

        except Exception as e:
            pipeline_result["state"] = "error"
            pipeline_result["error_message"] = str(e)
            pipeline_result["execution_time_ms"] = int((time.time() - start_time) * 1000)
            logger.error(f"流水线执行失败: {e}")
            return pipeline_result

    def run_demo_scenario(self, scenario_id: str) -> dict:
        """运行Demo场景"""
        if not self.data:
            return {"error": "模拟数据服务未初始化"}

        scenario = self.data.get_demo_scenario(scenario_id)
        if not scenario:
            return {"error": f"场景 {scenario_id} 不存在"}

        # 获取触发告警
        trigger_alert_id = scenario.get("trigger_alert_id", "")
        alert = self.data.get_alert_by_id(trigger_alert_id)
        if not alert:
            return {"error": f"告警 {trigger_alert_id} 不存在"}

        return self.execute_full_pipeline(alert)

    def get_all_scenarios(self) -> dict:
        """获取所有可用Demo场景"""
        if self.data:
            return self.data.get_all_scenarios()
        return {}