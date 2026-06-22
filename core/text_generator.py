"""
配文生成模块
根据表情标签和风格，调用文心一言生成表情包文案
内置容错机制：当API不可用时自动使用模板文案
"""

import random
from api.ernie_client import ernie_client


# 内置模板文案库（AI不可用时的兜底方案）
FALLBACK_TEMPLATES = {
    "沙雕": {
        "smile": ["我不要我觉得，我要我觉得", "这就是命，不接受反驳",
                  "今天也是元气满满的一天", "笑就完了", "快乐就是这么简单"],
        "laugh": ["哈哈哈哈哈哈", "笑出猪叫", "笑到头秃了",
                 "这谁顶得住啊", "哈哈哈哈不行了我"],
        "sad": ["成年人的崩溃只在一瞬间", "没事，就是突然emo了",
               "心里苦但我说不出", "算了，都怪自己"],
        "angry": ["忍一时越想越气", "我真的很生气，你看得出来吗？",
                 "别惹我，我很凶的", "气死我了气死我了"],
        "surprise": ["什么情况？？！", "我是谁我在哪", "这剧情走向不对啊",
                    "我的下巴呢？掉了。"],
        "neutral": ["一切随缘吧", "无所谓，我会出手", "佛系青年上线",
                   "保持冷静保持优雅", "看透不说透"],
        "fear": ["救命啊妈妈！", "社死了社死了", "我想找个洞钻进去",
                "当场去世"],
        "disgust": ["退！退！退！", "这是什么鬼东西", "不想理，告辞",
                  "离我远点谢谢"],
        "none": ["面无表情.jpg", "内心毫无波澜甚至有点想笑",
                "此时无声胜有声"]
    },
    "文艺": {
        "smile": ["世间美好与你环环相扣", "愿你眼里总有光芒",
                  "温柔半两，从容一生"],
        "laugh": ["大笑是治愈一切的良药", "快乐不需要理由"],
        "sad": ["后来我们什么都有了，只是没有了我们",
               "有些人见一面就是最后一面"],
        "angry": ["愤怒是无能的表现", "风起时，我只愿静观其变"],
        "surprise": ["生活总是不按剧本走", "命运总爱开这种玩笑"],
        "neutral": ["岁月静好，现世安稳", "心有山海，静而无边"],
        "fear": ["最大的恐惧源于未知", "黑夜给了我黑色的眼睛"],
        "disgust": ["与其厌恶不如远离", "不必强融不属于你的圈子"],
        "none": ["沉默是金，无言是银", "淡然处之，泰然安之"]
    },
    "毒舌": {
        "smile": ["你开心就好，别来烦我", "笑这么开心，欠你钱了？",
                  "你的笑容里藏着刀"],
        "laugh": ["笑点这么低吗？", "建议去检查一下面部神经",
                 "控制一下，形象要紧"],
        "sad": ["哭有用的话还要警察干嘛", "没人同情你，真的",
              "收起那不值钱的眼泪"],
        "angry": ["发火说明你输了", "深呼吸，别暴露智商"],
        "surprise": ["大惊小怪的没见过世面吗？", "这也能让你惊讶？"],
        "neutral": ["装什么淡定呢", "面无表情是因为无话可说"],
        "fear": ["怂就承认呗", "胆子比针眼还小"],
        "disgust": ["嫌弃写在脸上了吗", "高冷是装的吧"],
        "none": ["你是机器人吗", "这张脸是用来当壁纸的吗"]
    },
    "温馨": {
        "smile": ["今天的你也在闪闪发光呢", "微笑是最美的语言",
                  "你笑起来真好看"],
        "laugh": ["快乐会传染的哦", "和你在一起就很开心"],
        "sad": ["抱抱你，一切都会好的", "难过的时候记得还有我们在"],
        "angry": ["深呼吸，慢慢来", "别生气，不值得伤害自己"],
        "surprise": ["惊喜总在不经意间出现", "每一天都是礼物"],
        "neutral": ["平静也是一种力量", "稳住，你能行的"],
        "fear": ["别怕，我在呢", "勇敢一点，你可以的"],
        "disgust": ["远离让你不开心的人和事", "保护好自己的心情"],
        "none": ["做最真实的自己就好", "平凡的日子也值得珍惜"]
    }
}


class TextGenerator:
    """表情包配文生成器（含AI+模板双模式）"""

    # 支持的风格列表
    STYLES = ["沙雕", "文艺", "毒舌", "温馨"]

    def generate(
        self,
        expression_label: str,
        style: str = "沙雕",
        max_length: int = 20,
        allow_fallback: bool = True
    ) -> dict:
        """
        生成单条配文（优先AI生成，失败时使用模板）

        Args:
            expression_label: 表情标签（smile/laugh/sad等）
            style: 文案风格
            max_length: 最大字数
            allow_fallback: AI失败时是否使用内置模板

        Returns:
            dict: {"success": bool, "text": str, ...}
        """
        if style not in self.STYLES:
            style = "沙雕"

        # 尝试AI生成
        result = ernie_client.generate_meme_text(expression_label, style, max_length)

        if result["success"]:
            return result

        # AI失败 → 使用内置模板兜底
        if allow_fallback:
            fallback_text = self._get_fallback_text(expression_label, style)
            return {
                "success": True,
                "text": fallback_text,
                "style": f"{style}(模板)",
                "expression": expression_label,
                "_fallback": True  # 标记为模板文案
            }

        # 不允许兜底则返回错误
        return result

    def _get_fallback_text(self, expression_label: str, style: str) -> str:
        """从内置模板中随机选择一条文案"""
        templates = FALLBACK_TEMPLATES.get(style, FALLBACK_TEMPLATES["沙雕"])
        texts = templates.get(expression_label, templates.get("neutral", ["表情包生成成功"]))
        return random.choice(texts)

    def generate_options(
        self,
        expression_label: str,
        style: str = "沙雕",
        count: int = 3,
        max_length: int = 20
    ) -> list:
        """
        生成多条备选配文

        Args:
            expression_label: 表情标签
            style: 文案风格
            count: 生成条数（1-5）
            max_length: 最大字数

        Returns:
            list[dict]: 备选配文列表
        """
        count = max(1, min(5, count))

        # 先尝试批量AI生成
        results = ernie_client.generate_batch(expression_label, style, count, max_length)

        # 如果AI全部失败，用模板补充
        if len(results) == 0 and count > 0:
            templates = FALLBACK_TEMPLATES.get(style, FALLBACK_TEMPLATES["沙雕"])
            texts = templates.get(expression_label, templates.get("neutral", []))
            for t in random.sample(texts, min(count, len(texts))):
                results.append({
                    "success": True,
                    "text": t,
                    "style": f"{style}(模板)",
                    "expression": expression_label
                })

        return results


# 全局实例
text_generator = TextGenerator()
