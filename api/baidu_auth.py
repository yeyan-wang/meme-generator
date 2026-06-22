"""
百度AI平台鉴权模块
负责获取和缓存 Access Token
"""

import requests
import time
import threading
from config.settings import BAIDU_API_KEY, BAIDU_SECRET_KEY


class BaiduAuth:
    """百度AI平台鉴权管理器，自动刷新Access Token"""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        """单例模式，全局共享一个鉴权实例"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._token = None
                    cls._instance._expire_time = 0
        return cls._instance

    @property
    def token(self) -> str:
        """获取有效的 Access Token，过期自动刷新"""
        if self._token is None or time.time() >= self._expire_time:
            self._refresh_token()
        return self._token

    def _refresh_token(self):
        """向百度服务器请求新的 Access Token"""
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": BAIDU_API_KEY,
            "client_secret": BAIDU_SECRET_KEY
        }

        try:
            response = requests.post(url, params=params, timeout=10)
            result = response.json()

            if "access_token" in result:
                self._token = result["access_token"]
                # Token 有效期30天，提前1小时刷新
                expires_in = result.get("expires_in", 2592000)
                self._expire_time = time.time() + expires_in - 3600
                print(f"[鉴权] Access Token 获取成功，有效期至: "
                      f"{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self._expire_time))}")
            else:
                raise Exception(f"获取Token失败: {result.get('error_description', '未知错误')}")

        except requests.RequestException as e:
            raise Exception(f"网络请求失败: {e}")

    def force_refresh(self):
        """强制刷新 Token"""
        self._token = None
        self._expire_time = 0
        return self.token


# 全局鉴权实例
auth = BaiduAuth()
