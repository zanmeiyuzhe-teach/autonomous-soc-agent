"""自主安全运营多智能体系统 - 通知服务"""
import json
import logging
import requests

logger = logging.getLogger(__name__)


class NotificationService:
    """发送通知到Slack/钉钉/飞书"""

    def __init__(self, config):
        self.channel = config.NOTIFICATION_CHANNEL
        self.slack_url = config.SLACK_WEBHOOK_URL
        self.dingtalk_url = config.DINGTALK_WEBHOOK_URL
        self.dingtalk_secret = config.DINGTALK_SECRET
        self.feishu_url = config.FEISHU_WEBHOOK_URL

    def send_approval_request(self, playbook_data: dict, chain_data: dict):
        """发送Playbook审批请求"""
        message = self._format_approval_message(playbook_data, chain_data)
        self._send(message)

    def send_review_request(self, chain_data: dict, enrichment_data: dict):
        """发送低置信度结果审核请求"""
        message = self._format_review_message(chain_data, enrichment_data)
        self._send(message)

    def send_incident_alert(self, incident_data: dict):
        """发送事件告警通知"""
        message = self._format_incident_message(incident_data)
        self._send(message)

    def _format_approval_message(self, playbook, chain) -> dict:
        severity = chain.get("severity", "unknown")
        confidence = chain.get("overall_confidence", 0)
        return {
            "title": f"[审批请求] {severity.upper()}级别安全事件 - 置信度{confidence:.0%}",
            "text": f"攻击链推理完成，置信度{confidence:.0%}，严重性{severity}。请审核响应剧本。",
            "markdown": True,
        }

    def _format_review_message(self, chain, enrichment) -> dict:
        severity = chain.get("severity", "unknown")
        confidence = chain.get("overall_confidence", 0)
        return {
            "title": f"[人工审核] {severity.upper()}级别事件 - 置信度低于阈值",
            "text": f"攻击链置信度{confidence:.0%}，低于自动响应阈值(85%)。请人工审核分析结果。",
            "markdown": True,
        }

    def _format_incident_message(self, incident) -> dict:
        return {
            "title": f"[事件报告] {incident.get('incident_id', 'unknown')}",
            "text": f"安全事件已完成事后溯源分析。",
            "markdown": True,
        }

    def _send(self, message: dict):
        """根据配置的渠道发送通知"""
        if self.channel == "slack" and self.slack_url:
            self._send_slack(message)
        elif self.channel == "dingtalk" and self.dingtalk_url:
            self._send_dingtalk(message)
        elif self.channel == "feishu" and self.feishu_url:
            self._send_feishu(message)
        else:
            logger.info(f"通知渠道未配置或URL为空，跳过通知发送: channel={self.channel}")

    def _send_slack(self, message: dict):
        try:
            payload = {
                "text": message.get("title", ""),
                "blocks": [{"type": "section", "text": {"type": "mrkdwn", "text": message.get("text", "")}}]
            }
            requests.post(self.slack_url, json=payload, timeout=10)
            logger.info("Slack通知发送成功")
        except Exception as e:
            logger.error(f"Slack通知发送失败: {e}")

    def _send_dingtalk(self, message: dict):
        try:
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "title": message.get("title", ""),
                    "text": message.get("text", ""),
                }
            }
            requests.post(self.dingtalk_url, json=payload, timeout=10)
            logger.info("钉钉通知发送成功")
        except Exception as e:
            logger.error(f"钉钉通知发送失败: {e}")

    def _send_feishu(self, message: dict):
        try:
            payload = {
                "msg_type": "interactive",
                "card": {
                    "header": {"title": {"tag": "plain_text", "content": message.get("title", "")}},
                    "elements": [{"tag": "markdown", "content": message.get("text", "")}]
                }
            }
            requests.post(self.feishu_url, json=payload, timeout=10)
            logger.info("飞书通知发送成功")
        except Exception as e:
            logger.error(f"飞书通知发送失败: {e}")