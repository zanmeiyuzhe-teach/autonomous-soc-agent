"""Flask应用工厂"""
import os
from pathlib import Path
from flask import Flask
from config import get_config
from app.extensions import db, cors
from app.core.llm_client import LLMClient
from app.core.mitre_data import MitreData
from app.services.simulated_data_service import SimulatedDataService
from app.agents.orchestrator import OrchestratorAgent


def create_app(config_name="default"):
    """创建Flask应用"""
    app = Flask(__name__,
                template_folder=str(Path(__file__).parent / "web" / "templates"),
                static_folder=str(Path(__file__).parent / "web" / "static"))

    # 加载配置
    config_class = get_config(config_name)
    app.config.from_object(config_class)

    # 加载.env文件(如果存在)
    try:
        from dotenv import load_dotenv
        env_path = Path(__file__).parent.parent / ".env"
        if env_path.exists():
            load_dotenv(env_path)
    except ImportError:
        pass

    # 初始化扩展
    db.init_app(app)
    cors.init_app(app)

    # 初始化核心服务
    llm_config = config_class.LLM_CONFIG if hasattr(config_class, 'LLM_CONFIG') else config_class().LLM_CONFIG
    app.llm_client = LLMClient(llm_config)

    mitre_dir = config_class.MITRE_DATA_DIR if hasattr(config_class, 'MITRE_DATA_DIR') else str(Path(__file__).parent / "data" / "mitre_attack")
    app.mitre_data = MitreData(mitre_dir)

    sim_dir = config_class.SIMULATED_DATA_DIR if hasattr(config_class, 'SIMULATED_DATA_DIR') else str(Path(__file__).parent / "data" / "simulated")
    app.simulated_data = SimulatedDataService(sim_dir)

    # 初始化编排器
    app.orchestrator = OrchestratorAgent(
        llm_client=app.llm_client,
        mitre_data=app.mitre_data,
        simulated_data=app.simulated_data,
        config=config_class,
    )

    # 注册蓝图
    from app.api.v1 import api_v1_blueprint
    app.register_blueprint(api_v1_blueprint, url_prefix="/api/v1")

    from app.web.routes import web_blueprint
    app.register_blueprint(web_blueprint)

    # 创建数据库表
    with app.app_context():
        db.create_all()

    return app