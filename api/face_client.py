"""
百度人脸检测 API 封装
检测人脸并返回表情、年龄、性别等信息
"""

import base64
import requests
from api.baidu_auth import auth


class FaceClient:
    """百度人脸检测客户端"""

    # 人脸检测API地址
    DETECT_URL = "https://aip.baidubce.com/rest/2.0/face/v3/detect"

    # 百度表情类型映射
    EXPRESSION_MAP = {
        0: "none",       # 无表情
        1: "smile",      # 微笑
        2: "laugh"       # 大笑
    }

    # 百度情绪类型映射
    EMOTION_MAP = {
        "angry": "angry",
        "disgust": "disgust",
        "fear": "fear",
        "happy": "laugh",
        "sad": "sad",
        "surprise": "surprise",
        "neutral": "neutral"
    }

    def detect(self, image_path: str) -> dict:
        """
        检测图片中的人脸并返回表情信息

        Args:
            image_path: 图片文件路径

        Returns:
            dict: {
                "success": bool,
                "face_count": int,
                "faces": [
                    {
                        "expression": str,   # 表情标签
                        "expression_desc": str,  # 表情中文描述
                        "emotion": str,       # 情绪标签
                        "emotion_desc": str,  # 情绪中文描述
                        "age": int,
                        "gender": str,
                        "beauty": float,
                        "face_token": str,
                        "location": dict      # 人脸位置
                    }
                ],
                "error": str  # 仅失败时
            }
        """
        try:
            # 读取图片并转为Base64
            with open(image_path, "rb") as f:
                img_base64 = base64.b64encode(f.read()).decode("utf-8")

            # 构建请求参数
            params = {
                "image": img_base64,
                "image_type": "BASE64",
                "face_field": "expression,emotion,age,gender,beauty,faceshape,face_type",
                "max_face_num": 5  # 最多检测5张人脸
            }

            # 发送请求
            access_token = auth.token
            url = f"{self.DETECT_URL}?access_token={access_token}"
            headers = {"Content-Type": "application/json"}

            response = requests.post(url, json=params, headers=headers, timeout=15)
            result = response.json()

            # 解析结果
            if result.get("error_code") != 0:
                return {
                    "success": False,
                    "face_count": 0,
                    "faces": [],
                    "error": f"API错误: {result.get('error_msg', '未知错误')}"
                }

            face_list = result.get("result", {}).get("face_list", [])
            faces = []

            for face in face_list:
                # 提取表情
                expression_type = face.get("expression", {}).get("type", 0)
                expression_label = self.EXPRESSION_MAP.get(expression_type, "none")

                # 提取情绪
                emotion_type = face.get("emotion", {}).get("type", "neutral")
                emotion_label = self.EMOTION_MAP.get(emotion_type, "neutral")

                # 如果表情是无表情，优先使用情绪标签
                final_label = expression_label if expression_label != "none" else emotion_label

                # 中文描述映射
                expression_desc = {
                    "none": "无表情", "smile": "微笑", "laugh": "大笑",
                    "sad": "悲伤", "angry": "愤怒", "surprise": "惊讶",
                    "fear": "恐惧", "disgust": "厌恶", "neutral": "中性"
                }.get(final_label, "未知")

                faces.append({
                    "expression": final_label,
                    "expression_desc": expression_desc,
                    "emotion": emotion_label,
                    "emotion_desc": {
                        "angry": "愤怒", "disgust": "厌恶", "fear": "恐惧",
                        "happy": "开心", "sad": "悲伤", "surprise": "惊讶",
                        "neutral": "中性"
                    }.get(emotion_type, "未知"),
                    "age": face.get("age", 0),
                    "gender": face.get("gender", {}).get("type", "unknown"),
                    "beauty": face.get("beauty", 0),
                    "face_token": face.get("face_token", ""),
                    "location": face.get("location", {})
                })

            return {
                "success": True,
                "face_count": len(faces),
                "faces": faces
            }

        except FileNotFoundError:
            return {
                "success": False,
                "face_count": 0,
                "faces": [],
                "error": f"图片文件不存在: {image_path}"
            }
        except requests.RequestException as e:
            return {
                "success": False,
                "face_count": 0,
                "faces": [],
                "error": f"网络请求失败: {e}"
            }
        except Exception as e:
            return {
                "success": False,
                "face_count": 0,
                "faces": [],
                "error": f"检测失败: {e}"
            }


# 全局客户端实例
face_client = FaceClient()
