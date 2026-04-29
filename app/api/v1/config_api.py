"""系统配置和健康检查API"""
from flask import jsonify, current_app
from app.api.v1 import api_v1_blueprint


@api_v1_blueprint.route("/config/health", methods=["GET"])
def health_check():
    """系统健康检查"""
    return jsonify({
        "status": "healthy",
        "llm_provider": current_app.llm_client.get_active_provider_name(),
        "version": "1.0.0",
    })


@api_v1_blueprint.route("/config/llm-status", methods=["GET"])
def llm_status():
    """LLM提供商状态"""
    config = current_app.config
    return jsonify({
        "active_provider": current_app.llm_client.get_active_provider_name(),
        "total_tokens_used": current_app.llm_client.get_total_tokens(),
        "confidence_threshold": config.get("CONFIDENCE_THRESHOLD", 0.85),
    })


@api_v1_blueprint.route("/config/switch-provider", methods=["POST"])
def switch_provider():
    """切换LLM提供商"""
    from flask import request
    data = request.get_json() or {}
    provider = data.get("provider", "mock")
    current_app.llm_client.switch_provider(provider)
    return jsonify({"message": f"LLM提供商已切换为: {provider}", "provider": provider})