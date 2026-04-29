"""OpenAI LLM提供商"""


class OpenAIProvider:
    """OpenAI GPT系列模型提供商"""

    def __init__(self, config):
        self.config = config
        self.name = "openai"

    def generate(self, prompt: str, system_prompt: str = "",
                 max_tokens: int = 2000, temperature: float = 0.3):
        try:
            import openai
            client = openai.OpenAI(
                api_key=self.config.api_key,
                base_url=self.config.base_url,
            )
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            response = client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            from app.core.llm_client import LLMResponse
            return LLMResponse(
                text=response.choices[0].message.content,
                tokens_used=response.usage.total_tokens,
                model=self.config.model,
                provider="openai",
            )
        except ImportError:
            raise RuntimeError("openai包未安装，请运行: pip install openai")
        except Exception as e:
            raise RuntimeError(f"OpenAI API调用失败: {e}")