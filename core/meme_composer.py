"""
表情包合成模块
将人脸图片与配文合成为最终的表情包图片
支持多种布局、字体、颜色配置
"""

import os
import time
from PIL import Image, ImageDraw, ImageFont


class MemeComposer:
    """表情包合成器"""

    def __init__(self):
        self.font_path = self._find_chinese_font()

    def _find_chinese_font(self) -> str:
        """查找系统中可用的中文字体"""
        candidate_fonts = [
            "C:/Windows/Fonts/msyh.ttc",      # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",     # 黑体
            "C:/Windows/Fonts/simsun.ttc",     # 宋体
            "C:/Windows/Fonts/simkai.ttf",     # 楷体
            "C:/Windows/Fonts/STKAITI.TTF",    # 华文楷体
            "C:/Windows/Fonts/STHEITI.TTF",    # 华文黑体
        ]
        for font_path in candidate_fonts:
            if os.path.exists(font_path):
                return font_path
        return None

    def compose(
        self,
        image_path: str,
        text: str,
        output_path: str = None,
        width: int = 512,
        height: int = 512,
        font_size: int = 36,
        text_position: str = "bottom",
        text_color: tuple = (255, 255, 255),
        stroke_color: tuple = (0, 0, 0),
        bg_overlay: float = 0.3,
        stroke_width: int = 3
    ) -> dict:
        """
        合成表情包

        Args:
            image_path: 原始图片路径
            text: 配文内容
            output_path: 输出路径（默认自动生成）
            width: 输出宽度
            height: 输出高度
            font_size: 字体大小
            text_position: 配文位置（top/bottom/center）
            text_color: 文字颜色RGB
            stroke_color: 描边颜色RGB
            bg_overlay: 背景遮罩透明度（0-1）
            stroke_width: 描边宽度

        Returns:
            dict: {"success": bool, "output_path": str, "error": str}
        """
        try:
            # 打开并调整图片尺寸
            img = Image.open(image_path).convert("RGBA")
            img = img.resize((width, height), Image.LANCZOS)

            # 创建文字层
            text_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(text_layer)

            # 加载字体
            if self.font_path:
                font = ImageFont.truetype(self.font_path, font_size)
            else:
                font = ImageFont.load_default()

            # 自动换行处理
            text_lines = self._wrap_text(text, font, width - 40)
            line_height = font_size + 8
            total_text_height = len(text_lines) * line_height

            # 根据位置参数确定Y坐标
            if text_position == "top":
                y = 20
            elif text_position == "center":
                y = (height - total_text_height) // 2
            else:  # bottom
                y = height - total_text_height - 20

            # 逐行绘制文字（带描边效果）
            for line in text_lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                x = (width - text_width) // 2

                # 绘制描边
                for adj_x in range(-stroke_width, stroke_width + 1):
                    for adj_y in range(-stroke_width, stroke_width + 1):
                        draw.text(
                            (x + adj_x, y + adj_y),
                            line,
                            font=font,
                            fill=stroke_color + (255,)
                        )

                # 绘制文字
                draw.text((x, y), line, font=font, fill=text_color + (255,))
                y += line_height

            # 在文字区域添加半透明背景条
            if bg_overlay > 0:
                overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
                overlay_draw = ImageDraw.Draw(overlay)

                if text_position == "bottom":
                    bar_y = height - total_text_height - 30
                    overlay_draw.rectangle(
                        [(0, bar_y), (width, height)],
                        fill=(0, 0, 0, int(255 * bg_overlay))
                    )
                elif text_position == "top":
                    overlay_draw.rectangle(
                        [(0, 0), (width, total_text_height + 30)],
                        fill=(0, 0, 0, int(255 * bg_overlay))
                    )
                else:
                    bar_y = (height - total_text_height) // 2 - 15
                    overlay_draw.rectangle(
                        [(0, bar_y), (width, bar_y + total_text_height + 30)],
                        fill=(0, 0, 0, int(255 * bg_overlay))
                    )

                img = Image.alpha_composite(img, overlay)

            # 合并文字层
            img = Image.alpha_composite(img, text_layer)

            # 转为RGB并保存
            final_img = img.convert("RGB")

            # 确定输出路径
            if output_path is None:
                os.makedirs("output", exist_ok=True)
                timestamp = int(time.time() * 1000)
                output_path = f"output/meme_{timestamp}.png"

            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            final_img.save(output_path, "PNG", quality=95)

            return {
                "success": True,
                "output_path": output_path,
                "error": ""
            }

        except FileNotFoundError:
            return {"success": False, "output_path": "", "error": f"图片文件不存在: {image_path}"}
        except Exception as e:
            return {"success": False, "output_path": "", "error": f"合成失败: {e}"}

    def _wrap_text(self, text: str, font, max_width: int) -> list:
        """自动换行处理"""
        lines = []
        current_line = ""

        for char in text:
            test_line = current_line + char
            try:
                bbox = font.getbbox(test_line)
                text_width = bbox[2] - bbox[0]
            except AttributeError:
                text_width = len(test_line) * 20

            if text_width <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = char

        if current_line:
            lines.append(current_line)

        return lines if lines else [text]

    def compose_with_template(
        self,
        image_path: str,
        text: str,
        template: str = "classic",
        **kwargs
    ) -> dict:
        """
        使用预设模板合成表情包

        Args:
            image_path: 原始图片路径
            text: 配文
            template: 模板名称（classic/impact/minimal/dramatic）
        """
        templates = {
            "classic": {
                "text_position": "bottom",
                "font_size": 36,
                "text_color": (255, 255, 255),
                "stroke_color": (0, 0, 0),
                "bg_overlay": 0.3,
                "stroke_width": 3
            },
            "impact": {
                "text_position": "top",
                "font_size": 42,
                "text_color": (255, 255, 0),
                "stroke_color": (0, 0, 0),
                "bg_overlay": 0.0,
                "stroke_width": 4
            },
            "minimal": {
                "text_position": "bottom",
                "font_size": 28,
                "text_color": (255, 255, 255),
                "stroke_color": (80, 80, 80),
                "bg_overlay": 0.5,
                "stroke_width": 2
            },
            "dramatic": {
                "text_position": "center",
                "font_size": 48,
                "text_color": (255, 50, 50),
                "stroke_color": (0, 0, 0),
                "bg_overlay": 0.4,
                "stroke_width": 5
            }
        }

        template_params = templates.get(template, templates["classic"])
        template_params.update(kwargs)

        return self.compose(image_path, text, **template_params)


# 全局实例
meme_composer = MemeComposer()
