"""
智能表情包生成器 - 程序入口
启动PyQt5图形界面

使用前：
1. 在 config/settings.py 中填入你的百度AI平台 API_KEY 和 SECRET_KEY
2. 安装依赖：pip install -r requirements.txt
3. 运行：python main.py

开发者：吴楚勃（学号：423830213）
"""

import sys
import os

# 确保项目根目录在 Python 路径中
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from gui.main_window import MemeGeneratorWindow
from config.settings import APP_NAME, APP_VERSION


def main():
    """主函数"""
    # 高DPI适配
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    # 设置全局字体
    font = app.font()
    font.setFamily("Microsoft YaHei")
    font.setPointSize(10)
    app.setFont(font)

    # 创建并显示主窗口
    window = MemeGeneratorWindow()
    window.show()

    # 居中显示
    screen = app.primaryScreen().geometry()
    x = (screen.width() - window.width()) // 2
    y = (screen.height() - window.height()) // 2
    window.move(x, y)

    print(f"[{APP_NAME} v{APP_VERSION}] 程序启动成功")
    print(f"工作目录: {BASE_DIR}")
    print(f"输出目录: {os.path.join(BASE_DIR, 'output')}")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
