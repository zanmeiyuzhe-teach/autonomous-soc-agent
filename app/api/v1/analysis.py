"""分析API端点(上下文富化+攻击链推理)"""
from flask import request, jsonify, current_app
from app.api.v1 import api_v1_blueprint


@api_v1_blueprint.route("/analysis/<alert_id>/enrich", methods=["POST"])
def run_enrichment(alert_id):
    """运行上下文富化"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404

    orchestrator = current_app.orchestrator
    result = orchestrator.context_enrichment.execute({"alert": alert})
    return jsonify(result)


@api_v1_blueprint.route("/analysis/<alert_id>/attack-chain", methods=["POST"])
def run_attack_chain(alert_id):
    """运行攻击链推理"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404

    # 先运行富化
    orchestrator = current_app.orchestrator
    enrichment = orchestrator.context_enrichment.execute({"alert": alert})

    # 再运行攻击链推理
    chain_result = orchestrator.attack_chain.execute({
        "alert": alert,
        "threat_card": enrichment,
    })
    return jsonify(chain_result)


@api_v1_blueprint.route("/analysis/<alert_id>", methods=["GET"])
def get_analysis(alert_id):
    """获取完整分析结果"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404

    orchestrator = current_app.orchestrator
    enrichment = orchestrator.context_enrichment.execute({"alert": alert})
    chain = orchestrator.attack_chain.execute({"alert": alert, "threat_card": enrichment})

    return jsonify({
        "alert_id": alert_id,
        "threat_card": enrichment,
        "attack_narrative": chain,
    })