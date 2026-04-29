"""自主安全运营多智能体系统 - Agent抽象基类"""
import time
import logging
from app.core.data_models import AgentResult

logger = logging.getLogger(__name__)


class BaseAgent:
    """所有SOC Agent的抽象基类"""

    agent_name: str = "base"
    agent_id: str = "base"
    description: str = "基础Agent"

    def __init__(self, llm_client=None, mitre_data=None, simulated_data=None, config=None):
        self.llm = llm_client
        self.mitre = mitre_data
        self.data = simulated_data
        self.config = config
        self.logger = logging.getLogger(self.agent_id)

    def execute(self, input_data: dict) -> AgentResult:
        """统一执行入口"""
        start_time = time.time()
        try:
            validated = self.validate_input(input_data)
            result = self.process(validated)
            elapsed_ms = int((time.time() - start_time) * 1000)
            return AgentResult(
                agent_id=self.agent_id,
                output_data=result,
                confidence_score=result.get("confidence_score", 0.0) if isinstance(result, dict) else 0.0,
                severity=result.get("severity", "medium") if isinstance(result, dict) else "medium",
                reasoning_trace=result.get("reasoning_trace", []) if isinstance(result, dict) else [],
                execution_time_ms=elapsed_ms,
                llm_tokens_used=result.get("llm_tokens_used", 0) if isinstance(result, dict) else 0,
                status="success",
            )
        except Exception as e:
            elapsed_ms = int((time.time() - start_time) * 1000)
            self.logger.error(f"Agent执行失败: {e}")
            return AgentResult(
                agent_id=self.agent_id,
                status="error",
                error_message=str(e),
                execution_time_ms=elapsed_ms,
            )

    def validate_input(self, input_data: dict) -> dict:
        """验证输入数据"""
        if not isinstance(input_data, dict):
            raise ValueError(f"{self.agent_name}需要dict类型输入")
        return input_data

    def process(self, validated_input: dict) -> dict:
        """核心处理逻辑，子类必须实现"""
        raise NotImplementedError(f"{self.agent_name}必须实现process方法")