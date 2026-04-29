"""Web UI路由"""
from flask import render_template, current_app
from flask import Blueprint

web_blueprint = Blueprint("web", __name__)


@web_blueprint.route("/")
def dashboard():
    """主页仪表板"""
    simulated = current_app.simulated_data
    alerts = simulated.query_siem_alerts()[:10]
    stats = {
        "total_alerts": len(simulated.query_siem_alerts()),
        "llm_provider": current_app.llm_client.get_active_provider_name(),
    }
    return render_template("dashboard.html", alerts=alerts, stats=stats)


@web_blueprint.route("/alerts")
def alerts_list():
    """告警列表"""
    simulated = current_app.simulated_data
    alerts = simulated.query_siem_alerts()
    return render_template("alerts.html", alerts=alerts)


@web_blueprint.route("/alerts/<alert_id>")
def alert_detail(alert_id):
    """告警详情"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    if not alert:
        return render_template("error.html", message=f"告警 {alert_id} 不存在")
    return render_template("alert_detail.html", alert=alert)


@web_blueprint.route("/analysis/<alert_id>")
def analysis_view(alert_id):
    """分析结果视图"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    return render_template("analysis.html", alert=alert, alert_id=alert_id)


@web_blueprint.route("/attack-chain/<alert_id>")
def attack_chain_view(alert_id):
    """攻击链可视化"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    return render_template("attack_chain.html", alert=alert, alert_id=alert_id)


@web_blueprint.route("/playbook/<alert_id>")
def playbook_view(alert_id):
    """响应剧本视图"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    return render_template("playbook.html", alert=alert, alert_id=alert_id)


@web_blueprint.route("/incident/<alert_id>")
def incident_review(alert_id):
    """事后溯源视图"""
    simulated = current_app.simulated_data
    alert = simulated.get_alert_by_id(alert_id)
    return render_template("incident_review.html", alert=alert, alert_id=alert_id)


@web_blueprint.route("/mitre-matrix")
def mitre_matrix():
    """ATT&CK矩阵热力图"""
    mitre = current_app.mitre_data
    grid = mitre.get_matrix_grid()
    tactics = mitre.tactics if isinstance(mitre.tactics, list) else []
    return render_template("mitre_matrix.html", grid=grid, tactics=tactics)


@web_blueprint.route("/demo")
def demo_launcher():
    """Demo启动页"""
    orchestrator = current_app.orchestrator
    scenarios = orchestrator.get_all_scenarios()
    return render_template("demo.html", scenarios=scenarios)


@web_blueprint.route("/config")
def config_page():
    """系统配置页"""
    return render_template("config.html",
                           llm_provider=current_app.llm_client.get_active_provider_name(),
                           llm_tokens=current_app.llm_client.get_total_tokens())