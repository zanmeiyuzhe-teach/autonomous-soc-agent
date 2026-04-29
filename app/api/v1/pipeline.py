"""流水线编排API端点"""
from flask import request, jsonify, current_app
from app.api.v1 import api_v1_blueprint


@api_v1_blueprint.route("/pipeline/run", methods=["POST"])
def run_pipeline():
    """运行完整流水线"""
    data = request.get_json() or {}
    alert_id = data.get("alert_id", "")

    if alert_id:
        simulated = current_app.simulated_data
        alert = simulated.get_alert_by_id(alert_id)
        if not alert:
            return jsonify({"error": f"告警 {alert_id} 不存在"}), 404
    else:
        alert = data.get("alert", {})
        if not alert:
            return jsonify({"error": "需要提供alert_id或alert数据"}), 400

    orchestrator = current_app.orchestrator
    result = orchestrator.execute_full_pipeline(alert)
    return jsonify(result)


@api_v1_blueprint.route("/pipeline/run-demo", methods=["POST"])
def run_demo():
    """一键运行Demo场景"""
    data = request.get_json() or {}
    scenario_id = data.get("scenario_id", "scenario_1")

    orchestrator = current_app.orchestrator
    result = orchestrator.run_demo_scenario(scenario_id)

    if "error" in result:
        return jsonify(result), 400

    return jsonify(result)


@api_v1_blueprint.route("/pipeline/scenarios", methods=["GET"])
def list_scenarios():
    """列出所有可用Demo场景"""
    orchestrator = current_app.orchestrator
    scenarios = orchestrator.get_all_scenarios()
    return jsonify(scenarios)


@api_v1_blueprint.route("/pipeline/status/<run_id>", methods=["GET"])
def pipeline_status(run_id):
    """查询流水线执行状态"""
    return jsonify({"run_id": run_id, "status": "completed"})