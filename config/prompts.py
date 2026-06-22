"""
Prompt模板 - 根据表情类型和文案风格生成配文
每种风格对应不同的人设和语言风格
"""

# 文案风格配置
STYLE_CONFIG = {
    "沙雕": {
        "persona": "你是一个沙雕网友，说话搞笑离谱，喜欢用网络梗和谐音梗",
        "tone": "幽默、无厘头、接地气",
        "example": "我不要你觉得，我要我觉得"
    },
    "文艺": {
        "persona": "你是一个文艺青年，说话诗意含蓄，喜欢用比喻和意境",
        "tone": "优美、含蓄、有画面感",
        "example": "世间所有的相遇都是久别重逢"
    },
    "毒舌": {
        "persona": "你是一个毒舌吐槽高手，说话犀利刻薄但不过分伤人",
        "tone": "尖锐、讽刺、一针见血",
        "example": "你的智商就像你的发际线，越来越靠后"
    },
    "温馨": {
        "persona": "你是一个温暖治愈系的朋友，说话鼓励人心，给人力量",
        "tone": "温柔、鼓励、充满正能量",
        "example": "今天的你也在闪闪发光呢"
    }
}

# 表情标签映射
EXPRESSION_MAP = {
    "none": "无表情",
    "smile": "微笑",
    "laugh": "大笑",
    "sad": "悲伤",
    "angry": "愤怒",
    "surprise": "惊讶",
    "fear": "恐惧",
    "disgust": "厌恶",
    "neutral": "中性"
}

# 表情标签 → 表情包主题建议
EXPRESSION_THEME = {
    "none": "佛系/淡定/无所谓",
    "smile": "开心/得意/满足",
    "laugh": "狂笑/爆笑/喜极而泣",
    "sad": "emo/伤心/破防",
    "angry": "生气/暴躁/无语",
    "surprise": "震惊/意外/没想到",
    "fear": "害怕/慌张/社死",
    "disgust": "嫌弃/鄙视/不想理",
    "neutral": "冷漠/看透/无聊"
}


def build_prompt(expression_label: str, style: str = "沙雕", max_length: int = 20) -> str:
    """
    根据表情标签和风格构建文心一言的Prompt
    
    Args:
        expression_label: 表情标签（如 smile, laugh）
        style: 文案风格（沙雕/文艺/毒舌/温馨）
        max_length: 最大文案字数
    
    Returns:
        构建好的Prompt字符串
    """
    style_conf = STYLE_CONFIG.get(style, STYLE_CONFIG["沙雕"])
    theme = EXPRESSION_THEME.get(expression_label, "日常")

    prompt = f"""{style_conf['persona']}。

现在要根据一张人物表情照片生成表情包配文。
照片中的人表情是：{theme}
要求：
1. 语气{style_conf['tone']}
2. 配文不超过{max_length}个字
3. 只输出配文内容本身，不要任何解释、标号、引号
4. 配文要适合放在表情包上，简短有力
5. 参考风格示例：{style_conf['example']}

直接输出一条配文："""

    return prompt
