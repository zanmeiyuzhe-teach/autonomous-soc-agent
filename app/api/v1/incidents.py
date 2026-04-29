"""事后溯源API端点"""
from flask import jsonify, current_app
from app.api.v1 import api_v1_blueprint


@api_v1_blueprint.route("/incidents/<alert_id>/review", methods=["POST"])
def generate_review(alert_id):
    """生成事后溯源报告"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404

    orchestrator = current_app.orchestrator
    # 运行全流水线
    pipeline_result = orchestrator.execute_full_pipeline(alert)
    review = pipeline_result.get("incident_review", {})
    return jsonify(review)


@api_v1_blueprint.route("/incidents/<alert_id>", methods=["GET"])
def get_incident(alert_id):
    """获取事件详情"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404
    return jsonify(alert)