"""
Token 计数工具模块
提供简单的中英文混合文本 Token 估算功能。
使用字符比例法估算（中文约 1 字 ≈ 1.5 token，英文约 1 词 ≈ 1.3 token）。
"""

import re


def estimate_tokens(text: str) -> int:
    """
    估算文本的 Token 数量。

    估算规则（经验值，非精确计算）:
    - 中文字符: 每个字符 ≈ 1.5 token
    - 英文单词: 每个单词 ≈ 1.3 token
    - 数字/标点: 每个 ≈ 0.5 token

    Args:
        text: 输入文本

    Returns:
        估算的 Token 数量（整数）
    """
    if not text:
        return 0

    # 统计中文字符
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))

    # 统计英文单词
    english_words = len(re.findall(r'[a-zA-Z]+', text))

    # 剩余数字和标点
    remaining = len(text) - chinese_chars - sum(
        len(w) for w in re.findall(r'[a-zA-Z]+', text)
    )

    tokens = chinese_chars * 1.5 + english_words * 1.3 + remaining * 0.5
    return max(1, int(tokens))


def count_messages_tokens(messages: list[dict]) -> int:
    """
    计算一组消息的总 Token 数。

    Args:
        messages: 消息列表，每项包含 role 和 content

    Returns:
        总 Token 估算值
    """
    total = 0
    for msg in messages:
        content = msg.get("content", "")
        total += estimate_tokens(content)
        # 每条消息的角色标记约占 4 token
        total += 4
    return total
