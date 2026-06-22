"""
文心一言 API 封装 - 支持多通道自动降级
优先级: 千帆官方SDK -> 百度AI开放平台 -> 本地模板库
"""

import os
import json
import threading
from config.settings import (
    ERNIE_MODEL,
    QIANFAN_API_KEY, QIANFAN_SECRET_KEY,
    BAIDU_API_KEY, BAIDU_SECRET_KEY
)
from config.prompts import build_prompt


def _extract_text_from_response(resp) -> str:
    """从千帆SDK响应中提取文案，兼容多种返回格式"""
    body = getattr(resp, 'body', None)
    if not body:
        return ""

    # 格式1：旧版文心格式 {'result': '...'}
    text = body.get("result", "")
    if text and isinstance(text, str) and text.strip():
        return text.strip()

    # 格式2：OpenAI兼容格式 {'choices': [{'message': {'content': '...'}}]}
    choices = body.get("choices", [])
    if choices and len(choices) > 0:
        message = choices[0].get("message", {})
        text = message.get("content", "")
        if text and isinstance(text, str) and text.strip():
            return text.strip()

    return ""


class ErnieClient:
    """文心一言大模型客户端（三通道自动降级）"""

    def __init__(self):
        self._sdk_chat = None
        self._sdk_init_error = None

    def _get_sdk_client(self):
        """懒初始化千帆SDK客户端"""
        if self._sdk_chat is not None or self._sdk_init_error is not None:
            return self._sdk_chat

        try:
            from qianfan import ChatCompletion

            ak = QIANFAN_API_KEY or ""
            sk = QIANFAN_SECRET_KEY or ""

            if not ak or not sk:
                self._sdk_init_error = "千帆AK/SK未配置"
                return None

            os.environ['QIANFAN_ACCESS_KEY'] = ak
            os.environ['QIANFAN_SECRET_KEY'] = sk

            self._sdk_chat = ChatCompletion()
            print("[Ernie] 千帆SDK初始化成功")
            return self._sdk_chat

        except ImportError:
            self._sdk_init_error = "qianfan SDK未安装 (pip install qianfan)"
            return None
        except Exception as e:
            self._sdk_init_error = f"SDK初始化失败: {e}"
            return None

    def generate_meme_text(
        self,
        expression_label: str,
        style: str = "沙雕",
        max_length: int = 20,
        custom_prompt: str = None
    ) -> dict:
        """
        根据表情生成表情包配文（三通道自动降级）

        Args:
            expression_label: 表情标签
            style: 文案风格
            max_length: 最大字数
            custom_prompt: 自定义Prompt

        Returns:
            dict: {"success": bool, "text": str, "_channel": str, ...}
        """
        if custom_prompt:
            prompt = custom_prompt
        else:
            prompt = build_prompt(expression_label, style, max_length)

        # ====== 通道1：千帆SDK ======
        sdk = self._get_sdk_client()
        if sdk is not None:
            result = self._call_qianfan_sdk(sdk, prompt, ERNIE_MODEL, max_length)
            if result["success"]:
                result["_channel"] = "qianfan-sdk"
                return result
            print(f"[Ernie] 千帆SDK失败: {result.get('error')}, 尝试下一通道...")

        # ====== 通道2：百度AI开放平台 (wenxinworkshop) ======
        if BAIDU_API_KEY and BAIDU_SECRET_KEY:
            result = self._call_bce_workshop(prompt, ERNIE_MODEL, max_length)
            if result["success"]:
                result["_channel"] = "bce-workshop"
                return result
            print(f"[Ernie] 百度AI平台失败: {result.get('error')}")

        # ====== 全部失败 ======
        return {
            "success": False,
            "text": "",
            "style": style,
            "expression": expression_label,
            "error": "所有AI通道均不可用",
            "_channel": "none"
        }

    def _call_qianfan_sdk(self, sdk, prompt: str, model_name: str, max_length: int) -> dict:
        """通过千帆官方SDK调用ERNIE"""
        try:
            resp = sdk.do(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                top_p=0.8,
                temperature=0.9,
                max_output_tokens=min(max_length * 4, 256),
            )

            text = _extract_text_from_response(resp)
            if text:
                # 去除可能的引号和长度限制
                text = text.strip('"\'""''')
                if len(text) > max_length:
                    text = text[:max_length]
                return {"success": True, "text": text}

            # 检查错误码
            code = getattr(resp, 'code', None)
            if code == 17 or "17" in str(getattr(resp, 'error', {})):
                return {
                    "success": False,
                    "error": f"未开通模型权限(code=17)，请到千帆平台开通 {model_name}"
                }
            elif code:
                err_msg = str(getattr(resp, 'error', {}))
                return {"success": False, "error": f"SDK错误 code={code} {err_msg[:100]}"}

            return {"success": False, "error": "返回内容为空"}

        except Exception as e:
            err_msg = str(e)
            if "17" in err_msg or "limit reached" in err_msg.lower():
                return {
                    "success": False,
                    "error": f"未开通模型权限 - code 17"
                }
            return {"success": False, "error": f"SDK异常: {e}"}

    def _call_bce_workshop(self, prompt: str, model: str, max_length: int) -> dict:
        """通过百度AI开放平台(wenxinworkshop)调用ERNIE"""
        try:
            import requests
            from api.baidu_auth import auth

            bce_token = auth.token
            url = f"https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/{model}?access_token={bce_token}"

            payload = {
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.9,
                "top_p": 0.8,
            }
            headers = {"Content-Type": "application/json"}
            resp = requests.post(url, json=payload, headers=headers, timeout=30)
            result = resp.json()

            if "result" in result:
                text = result["result"].strip().strip('"\'""''')
                if len(text) > max_length:
                    text = text[:max_length]
                return {"success": True, "text": text}

            error_code = result.get("error_code", 0)
            error_msg = result.get("error_msg", "")
            return {"success": False, "error": f"BCE {error_code}: {error_msg}"}

        except Exception as e:
            return {"success": False, "error": f"BCE请求异常: {e}"}

    def generate_batch(
        self,
        expression_label: str,
        style: str = "沙雕",
        count: int = 3,
        max_length: int = 20
    ) -> list:
        """批量生成多条备选配文"""
        results = []
        for i in range(count):
            result = self.generate_meme_text(expression_label, style, max_length)
            if result["success"]:
                results.append(result)
        return results


# 全局客户端实例
ernie_client = ErnieClient()
