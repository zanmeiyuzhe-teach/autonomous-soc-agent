"""告警API端点"""
from flask import request, jsonify, current_app
from app.api.v1 import api_v1_blueprint


@api_v1_blueprint.route("/alerts", methods=["GET"])
def list_alerts():
    """列出所有告警"""
    simulated = current_app.simulated_data
    filters = {}
    if request.args.get("source_host"):
        filters["source_host"] = request.args.get("source_host")
    if request.args.get("severity"):
        filters["severity"] = request.args.get("severity")
    alerts = simulated.query_siem_alerts(filters)
    return jsonify({"alerts": alerts, "total": len(alerts)})


@api_v1_blueprint.route("/alerts/<alert_id>", methods=["GET"])
def get_alert(alert_id):
    """获取告警详情"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404
    return jsonify(alert)


@api_v1_blueprint.route("/alerts/<alert_id>/triage", methods=["POST"])
def run_triage(alert_id):
    """对指定告警运行分诊"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": f"告警 {alert_id} 不存在"}), 404

    orchestrator = current_app.orchestrator
    triage_result = orchestrator.alert_triage.execute({"alert": alert})
    return jsonify(triage_result)