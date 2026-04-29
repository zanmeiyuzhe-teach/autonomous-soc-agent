"""响应剧本API端点"""
from flask import jsonify, current_app
from app.api.v1 import api_v1_blueprint


@api_v1_blueprint.route("/playbooks/<alert_id>", methods=["POST"])
def generate_playbook(alert_id):
    """生成响应剧本"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404

    orchestrator = current_app.orchestrator
    # 先完成分析
    enrichment = orchestrator.context_enrichment.execute({"alert": alert})
    chain = orchestrator.attack_chain.execute({"alert": alert, "threat_card": enrichment})
    playbook = orchestrator.playbook_generator.execute({"alert": alert, "attack_narrative": chain})

    return jsonify(playbook)


@api_v1_blueprint.route("/playbooks/<alert_id>/approve", methods=["POST"])
def approve_playbook(alert_id):
    """审批响应剧本"""
    return jsonify({"message": f"剧本 {alert_id} 已审批通过", "status": "approved"})