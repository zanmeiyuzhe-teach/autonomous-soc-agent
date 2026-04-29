"""自主安全运营多智能体系统 - 统一LLM客户端"""
import json
import time
import logging
from app.core.structured_output import StructuredOutputParser

logger = logging.getLogger(__name__)


class LLMResponse:
    """LLM响应容器"""
    def __init__(self, text: str, tokens_used: int = 0, model: str = "", provider: str = ""):
        self.text = text
        self.tokens_used = tokens_used
        self.model = model
        self.provider = provider


class LLMClient:
    """多提供商LLM统一客户端"""

    def __init__(self, config):
        self.config = config
        self.parser = StructuredOutputParser()
        self._providers = {}
        self._active_provider = None
        self._total_tokens = 0
        self._init_providers()

    def _init_providers(self):
        provider_name = self.config.active_provider
        if provider_name == "openai":
            from app.core.llm_providers.openai_provider import OpenAIProvider
            self._providers["openai"] = OpenAIProvider(self.config.openai)
            self._active_provider = self._providers["openai"]
        elif provider_name == "anthropic":
            from app.core.llm_providers.anthropic_provider import AnthropicProvider
            self._providers["anthropic"] = AnthropicProvider(self.config.anthropic)
            self._active_provider = self._providers["anthropic"]
        elif provider_name == "local":
            from app.core.llm_providers.local_provider import LocalProvider
            self._providers["local"] = LocalProvider(self.config.local)
            self._active_provider = self._providers["local"]
        else:
            from app.core.llm_providers.mock_provider import MockProvider
            self._providers["mock"] = MockProvider()
            self._active_provider = self._providers["mock"]

    def generate(self, prompt: str, system_prompt: str = "",
                 max_tokens: int = 2000, temperature: float = 0.3) -> LLMResponse:
        """生成LLM响应"""
        start = time.time()
        response = self._active_provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        elapsed = time.time() - start
        self._total_tokens += response.tokens_used
        logger.info(f"LLM调用: provider={response.provider}, tokens={response.tokens_used}, 耗时={elapsed:.2f}s")
        return response

    def generate_structured(self, prompt: str, output_schema: dict,
                            system_prompt: str = "") -> dict:
        """生成结构化JSON输出"""
        schema_str = json.dumps(output_schema, ensure_ascii=False, indent=2)
        formatted_prompt = (
            f"{prompt}\n\n"
            f"请严格按照以下JSON Schema格式返回结果:\n```json\n{schema_str}\n```\n"
            f"只返回JSON，不要包含任何其他文字。"
        )
        response = self.generate(formatted_prompt, system_prompt=system_prompt)
        parsed = self.parser.parse(response.text, output_schema)
        if parsed["success"]:
            return parsed["data"]
        logger.warning(f"结构化输出解析失败，返回原始文本")
        return {"raw_text": response.text, "parse_error": True}

    def switch_provider(self, provider_name: str):
        """动态切换LLM提供商"""
        if provider_name in self._providers:
            self._active_provider = self._providers[provider_name]
            logger.info(f"LLM提供商切换为: {provider_name}")
        else:
            logger.error(f"未知的LLM提供商: {provider_name}")

    def get_total_tokens(self) -> int:
        return self._total_tokens

    def get_active_provider_name(self) -> str:
        return self.config.active_provider