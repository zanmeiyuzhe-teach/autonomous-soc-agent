"""自主安全运营多智能体系统 - LLM结构化输出解析"""
import json
import re
import logging

logger = logging.getLogger(__name__)


class StructuredOutputParser:
    """解析LLM响应为结构化JSON对象"""

    def parse(self, raw_text: str, expected_schema: dict = None) -> dict:
        # 策略1: 直接JSON解析
        try:
            data = json.loads(raw_text)
            return {"success": True, "data": data}
        except json.JSONDecodeError:
            pass

        # 策略2: 从markdown代码块提取JSON
        json_match = re.search(r'```(?:json)?\s*\n(.*?)\n```', raw_text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(1))
                return {"success": True, "data": data}
            except json.JSONDecodeError:
                pass

        # 策略3: 查找JSON花括号内容
        brace_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', raw_text, re.DOTALL)
        if brace_match:
            try:
                data = json.loads(brace_match.group(0))
                return {"success": True, "data": data}
            except json.JSONDecodeError:
                pass

        # 策略4: 解析失败
        logger.warning("LLM结构化输出解析失败")
        return {"success": False, "raw_text": raw_text, "needs_review": True}