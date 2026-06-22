"""
人脸表情分析模块
封装百度人脸检测API，提供简洁的业务接口
"""

from api.face_client import face_client
from config.prompts import EXPRESSION_MAP


class FaceAnalyzer:
    """人脸表情分析器"""

    def analyze(self, image_path: str) -> dict:
        """
        分析图片中的人脸表情

        Args:
            image_path: 图片路径

        Returns:
            dict: {
                "success": bool,
                "primary_expression": str,     # 主人脸表情标签
                "primary_expression_desc": str, # 表情中文描述
                "face_count": int,              # 检测到的人脸数
                "faces": list,                  # 所有人脸信息
                "error": str                    # 错误信息
            }
        """
        result = face_client.detect(image_path)

        if not result["success"]:
            return {
                "success": False,
                "primary_expression": "neutral",
                "primary_expression_desc": "中性",
                "face_count": 0,
                "faces": [],
                "error": result.get("error", "人脸检测失败")
            }

        if result["face_count"] == 0:
            return {
                "success": False,
                "primary_expression": "neutral",
                "primary_expression_desc": "中性",
                "face_count": 0,
                "faces": [],
                "error": "未检测到人脸，请上传包含人脸的照片"
            }

        # 取第一张人脸作为主表情（通常是最大/最清晰的）
        primary = result["faces"][0]

        return {
            "success": True,
            "primary_expression": primary["expression"],
            "primary_expression_desc": primary["expression_desc"],
            "face_count": result["face_count"],
            "faces": result["faces"],
            "error": ""
        }

    def get_expression_summary(self, image_path: str) -> str:
        """
        获取图片表情的一句话摘要

        Returns:
            str: 如 "检测到1张人脸，表情为：微笑"
        """
        result = self.analyze(image_path)
        if not result["success"]:
            return result["error"]

        count = result["face_count"]
        expr = result["primary_expression_desc"]
        return f"检测到{count}张人脸，表情为：{expr}"


# 全局实例
face_analyzer = FaceAnalyzer()
