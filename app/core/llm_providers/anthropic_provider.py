"""Anthropic Claude LLM提供商"""


class AnthropicProvider:
    """Anthropic Claude系列模型提供商"""

    def __init__(self, config):
        self.config = config
        self.name = "anthropic"

    def generate(self, prompt: str, system_prompt: str = "",
                 max_tokens: int = 2000, temperature: float = 0.3):
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.config.api_key)

            response = client.messages.create(
                model=self.config.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt if system_prompt else "你是一个网络安全分析专家。",
                messages=[{"role": "user", "content": prompt}],
            )
            from app.core.llm_client import LLMResponse
            return LLMResponse(
                text=response.content[0].text,
                tokens_used=response.usage.input_tokens + response.usage.output_tokens,
                model=self.config.model,
                provider="anthropic",
            )
        except ImportError:
            raise RuntimeError("anthropic包未安装，请运行: pip install anthropic")
        except Exception as e:
            raise RuntimeError(f"Anthropic API调用失败: {e}")