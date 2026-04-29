"""自主安全运营多智能体系统 - 配置管理"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "app" / "data"
MITRE_DATA_DIR = DATA_DIR / "mitre_attack"
SIMULATED_DATA_DIR = DATA_DIR / "simulated"


class LLMProviderConfig:
    """单个LLM提供商的配置"""
    def __init__(self, api_key="", model="", base_url="", max_tokens=2000, temperature=0.3):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.max_tokens = max_tokens
        self.temperature = temperature


class LLMConfig:
    """LLM总配置"""
    def __init__(self):
        self.active_provider = os.environ.get("LLM_PROVIDER", "mock")
        self.openai = LLMProviderConfig(
            api_key=os.environ.get("OPENAI_API_KEY", ""),
            model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            max_tokens=int(os.environ.get("OPENAI_MAX_TOKENS", "2000")),
            temperature=float(os.environ.get("OPENAI_TEMPERATURE", "0.3")),
        )
        self.anthropic = LLMProviderConfig(
            api_key=os.environ.get("ANTHROPIC_API_KEY", ""),
            model=os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
            max_tokens=int(os.environ.get("ANTHROPIC_MAX_TOKENS", "2000")),
        )
        self.local = LLMProviderConfig(
            api_key=os.environ.get("LOCAL_LLM_API_KEY", "ollama"),
            model=os.environ.get("LOCAL_LLM_MODEL", "qwen2.5:7b"),
            base_url=os.environ.get("LOCAL_LLM_BASE_URL", "http://localhost:11434/v1"),
            max_tokens=int(os.environ.get("LOCAL_LLM_MAX_TOKENS", "2000")),
        )


class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URI", "sqlite:///soc_agent.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MITRE_DATA_DIR = str(MITRE_DATA_DIR)
    SIMULATED_DATA_DIR = str(SIMULATED_DATA_DIR)
    LLM_CONFIG = LLMConfig()
    AUTO_EXECUTE_CRITICAL = os.environ.get("AUTO_EXECUTE_CRITICAL", "false").lower() == "true"
    CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.85"))
    NOTIFICATION_CHANNEL = os.environ.get("NOTIFICATION_CHANNEL", "slack")
    SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL", "")
    DINGTALK_WEBHOOK_URL = os.environ.get("DINGTALK_WEBHOOK_URL", "")
    DINGTALK_SECRET = os.environ.get("DINGTALK_SECRET", "")
    FEISHU_WEBHOOK_URL = os.environ.get("FEISHU_WEBHOOK_URL", "")


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class ProductionConfig(BaseConfig):
    DEBUG = False


class TestingConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///soc_agent_test.db"
    LLM_CONFIG = LLMConfig()
    LLM_CONFIG.active_provider = "mock"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}


def get_config(config_name="default"):
    return config_map.get(config_name, DevelopmentConfig)