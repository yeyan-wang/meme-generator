"""
处理流水线模块
将人脸检测 → 配文生成 → 表情包合成串成完整流程
"""

import os
import time
from core.face_analyzer import face_analyzer
from core.text_generator import text_generator
from core.meme_composer import meme_composer


class Pipeline:
    """表情包生成流水线"""

    def __init__(self):
        self.callbacks = {}  # 进度回调

    def on(self, event: str, callback):
        """注册事件回调"""
        self.callbacks[event] = callback

    def _emit(self, event: str, data=None):
        """触发事件回调"""
        if event in self.callbacks:
            self.callbacks[event](data)

    def run(
        self,
        image_path: str,
        style: str = "沙雕",
        max_text_length: int = 20,
        output_path: str = None,
        width: int = 512,
        height: int = 512,
        font_size: int = 36,
        text_position: str = "bottom",
        text_color: tuple = (255, 255, 255),
        stroke_color: tuple = (0, 0, 0),
        bg_overlay: float = 0.3,
        template: str = None,
        custom_text: str = None
    ) -> dict:
        """
        执行完整的表情包生成流水线

        Args:
            image_path: 输入图片路径
            style: 文案风格
            max_text_length: 最大文案字数
            output_path: 输出路径
            width/height: 输出尺寸
            font_size: 字号
            text_position: 配文位置
            text_color/stroke_color: 文字/描边颜色
            bg_overlay: 遮罩透明度
            template: 预设模板（若指定则覆盖以上参数）
            custom_text: 自定义配文（若指定则跳过AI生成）

        Returns:
            dict: {
                "success": bool,
                "expression": str,         # 检测到的表情
                "expression_desc": str,     # 表情中文描述
                "text": str,               # 生成/使用的配文
                "output_path": str,        # 输出文件路径
                "face_count": int,
                "steps": dict,             # 各步骤耗时
                "error": str
            }
        """
        steps_time = {}
        total_start = time.time()

        # ========== 步骤1：人脸表情检测 ==========
        self._emit("progress", {"step": "人脸检测", "percent": 20})
        step_start = time.time()

        face_result = face_analyzer.analyze(image_path)
        steps_time["face_detect"] = round(time.time() - step_start, 2)

        if not face_result["success"]:
            return {
                "success": False,
                "expression": "",
                "expression_desc": "",
                "text": "",
                "output_path": "",
                "face_count": 0,
                "steps": steps_time,
                "error": face_result["error"]
            }

        expression = face_result["primary_expression"]
        expression_desc = face_result["primary_expression_desc"]

        # ========== 步骤2：生成配文 ==========
        self._emit("progress", {"step": "生成配文", "percent": 50})

        if custom_text:
            text = custom_text
            steps_time["text_generate"] = 0
        else:
            step_start = time.time()
            text_result = text_generator.generate(expression, style, max_text_length)
            steps_time["text_generate"] = round(time.time() - step_start, 2)

            if not text_result["success"]:
                return {
                    "success": False,
                    "expression": expression,
                    "expression_desc": expression_desc,
                    "text": "",
                    "output_path": "",
                    "face_count": face_result["face_count"],
                    "steps": steps_time,
                    "error": text_result.get("error", "配文生成失败")
                }
            text = text_result["text"]
            is_fallback = text_result.get("_fallback", False)

        # ========== 步骤3：合成表情包 ==========
        self._emit("progress", {"step": "合成表情包", "percent": 80})
        step_start = time.time()

        if template:
            compose_result = meme_composer.compose_with_template(
                image_path, text, template=template, output_path=output_path,
                width=width, height=height
            )
        else:
            compose_result = meme_composer.compose(
                image_path, text,
                output_path=output_path,
                width=width, height=height,
                font_size=font_size,
                text_position=text_position,
                text_color=text_color,
                stroke_color=stroke_color,
                bg_overlay=bg_overlay
            )

        steps_time["compose"] = round(time.time() - step_start, 2)
        steps_time["total"] = round(time.time() - total_start, 2)

        if not compose_result["success"]:
            return {
                "success": False,
                "expression": expression,
                "expression_desc": expression_desc,
                "text": text,
                "output_path": "",
                "face_count": face_result["face_count"],
                "steps": steps_time,
                "error": compose_result.get("error", "合成失败")
            }

        self._emit("progress", {"step": "完成！", "percent": 100})

        return {
            "success": True,
            "expression": expression,
            "expression_desc": expression_desc,
            "text": text,
            "output_path": compose_result["output_path"],
            "face_count": face_result["face_count"],
            "steps": steps_time,
            "is_fallback": is_fallback,  # 是否使用了模板文案
            "error": ""
        }

    def run_batch(
        self,
        image_paths: list,
        style: str = "沙雕",
        **kwargs
    ) -> list:
        """
        批量处理多张图片

        Args:
            image_paths: 图片路径列表
            style: 文案风格
            **kwargs: 其他参数同run()

        Returns:
            list[dict]: 每张图片的处理结果
        """
        results = []
        total = len(image_paths)

        for i, path in enumerate(image_paths):
            self._emit("progress", {
                "step": f"处理第 {i+1}/{total} 张",
                "percent": int((i / total) * 100)
            })
            result = self.run(path, style=style, **kwargs)
            results.append(result)

        return results


# 全局实例
pipeline = Pipeline()
