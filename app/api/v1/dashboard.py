"""仪表板数据API"""
from flask import jsonify, current_app
from app.api.v1 import api_v1_blueprint


@api_v1_blueprint.route("/dashboard/stats", methods=["GET"])
def dashboard_stats():
    """仪表板统计数据"""
    simulated = current_app.simulated_data
    alerts = simulated.query_siem_alerts()

    stats = {
        "total_alerts": len(alerts),
        "critical_count": len([a for a in alerts if a.get("severity") == "critical"]),
        "high_count": len([a for a in alerts if a.get("severity") == "high"]),
        "medium_count": len([a for a in alerts if a.get("severity") == "medium"]),
        "low_count": len([a for a in alerts if a.get("severity") == "low"]),
        "llm_provider": current_app.llm_client.get_active_provider_name(),
        "llm_tokens_used": current_app.llm_client.get_total_tokens(),
    }
    return jsonify(stats)


@api_v1_blueprint.route("/dashboard/alert-feed", methods=["GET"])
def alert_feed():
    """最近告警数据流"""
    simulated = current_app.simulated_data
    alerts = simulated.query_siem_alerts()
    # 返回最近10条
    recent = alerts[:10] if len(alerts) > 10 else alerts
    return jsonify({"alerts": recent})


@api_v1_blueprint.route("/dashboard/mitre-heatmap", methods=["GET"])
def mitre_heatmap():
    """MITRE ATT&CK热力图数据"""
    mitre = current_app.mitre_data
    grid = mitre.get_matrix_grid()
    return jsonify(grid)