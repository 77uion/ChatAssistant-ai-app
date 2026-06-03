"""
统一大模型 API 调用客户端
封装 OpenAI 兼容接口，支持 DeepSeek / 通义千问 / GLM 等所有兼容模型。
后续更换大模型只需修改 config.py 中的 BASE_URL 和 MODEL 即可，无需改动本文件。
"""

from typing import List, Dict, Optional

from openai import OpenAI

from backend.config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    MAX_RESPONSE_TOKENS,
    TEMPERATURE,
)


# ==================== 初始化大模型客户端 ====================
# 使用 OpenAI 兼容 SDK，可通过 config.py 切换任意兼容模型
# 例如: DeepSeek → https://api.deepseek.com
#       通义千问 → https://dashscope.aliyuncs.com/compatible-mode/v1
#       GLM → https://open.bigmodel.cn/api/paas/v4
client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL,
)


# ==================== 对话接口 ====================

def chat_completion(
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    temperature: float = TEMPERATURE,
    max_tokens: int = MAX_RESPONSE_TOKENS,
    stream: bool = False,
) -> str:
    """
    调用大模型进行对话（通用方法，与具体厂商解耦）。

    参数:
        messages:    对话消息列表，格式 [{"role": "user", "content": "你好"}, ...]
        model:       模型名称，默认使用 config.py 中的 DEEPSEEK_MODEL
        temperature: 生成温度 (0~2)，越高输出越随机
        max_tokens:  最大返回 Token 数
        stream:      是否启用流式输出（预留扩展）

    返回:
        大模型回复的文本内容

    异常:
        RuntimeError: API 调用失败时抛出，包含原始错误信息
    """
    try:
        response = client.chat.completions.create(
            model=model or DEEPSEEK_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
        )

        if stream:
            # 流式输出：拼接所有分块
            return "".join(
                chunk.choices[0].delta.content or ""
                for chunk in response
            )
        else:
            # 非流式：直接取第一条回复
            return response.choices[0].message.content or ""

    except Exception as e:
        raise RuntimeError(f"大模型 API 调用失败: {str(e)}")
