"""
PyQt5 主窗口 - 智能表情包生成器
集成图片上传、参数调节、一键生成、预览保存等完整交互
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QSpinBox,
    QSlider, QFileDialog, QMessageBox, QGroupBox,
    QStatusBar, QSplitter, QTextEdit, QRadioButton,
    QButtonGroup, QScrollArea, QApplication
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QPixmap, QImage, QFont, QIcon

from core.pipeline import pipeline
from config.settings import APP_NAME, APP_VERSION, DEVELOPER, STUDENT_ID


class GenerateThread(QThread):
    """后台生成线程，避免界面卡顿"""
    progress = pyqtSignal(str, int)   # step_name, percent
    finished = pyqtSignal(dict)        # result

    def __init__(self, params):
        super().__init__()
        self.params = params

    def run(self):
        pipeline.on("progress", lambda data: self.progress.emit(
            data.get("step", ""), data.get("percent", 0)
        ))

        result = pipeline.run(**self.params)
        self.finished.emit(result)


class MemeGeneratorWindow(QMainWindow):
    """智能表情包生成器主窗口"""

    def __init__(self):
        super().__init__()
        self.current_image_path = None
        self.current_meme_path = None
        self.generate_thread = None

        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(1100, 750)
        self.setStyleSheet(self._get_stylesheet())

        # 中央容器
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(12, 12, 12, 12)

        # ====== 左侧：图片区域 ======
        left_panel = QVBoxLayout()

        # 原图展示
        original_group = QGroupBox("📷 原始图片")
        original_layout = QVBoxLayout(original_group)
        self.original_label = QLabel("点击下方按钮上传照片\n支持 JPG / PNG / BMP 格式")
        self.original_label.setAlignment(Qt.AlignCenter)
        self.original_label.setMinimumSize(400, 300)
        self.original_label.setStyleSheet(
            "QLabel { background-color: #f0f0f0; border: 2px dashed #ccc; "
            "border-radius: 8px; font-size: 14px; color: #888; }"
        )
        original_layout.addWidget(self.original_label)

        # 按钮行
        btn_layout = QHBoxLayout()
        self.upload_btn = QPushButton("📁 上传照片")
        self.upload_btn.setMinimumHeight(40)
        self.upload_btn.setCursor(Qt.PointingHandCursor)
        btn_layout.addWidget(self.upload_btn)

        self.clear_btn = QPushButton("🗑 清除")
        self.clear_btn.setMinimumHeight(40)
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        btn_layout.addWidget(self.clear_btn)
        original_layout.addLayout(btn_layout)

        # 人脸信息
        self.face_info_label = QLabel("尚未检测到人脸")
        self.face_info_label.setStyleSheet("color: #666; font-size: 12px; padding: 4px;")
        original_layout.addWidget(self.face_info_label)

        left_panel.addWidget(original_group)

        # 结果展示
        result_group = QGroupBox("🎨 生成结果")
        result_layout = QVBoxLayout(result_group)
        self.result_label = QLabel("等待生成...")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setMinimumSize(400, 300)
        self.result_label.setStyleSheet(
            "QLabel { background-color: #fafafa; border: 2px solid #e0e0e0; "
            "border-radius: 8px; font-size: 14px; color: #aaa; }"
        )
        result_layout.addWidget(self.result_label)

        # 配文与保存
        info_layout = QHBoxLayout()
        self.meme_text_label = QLabel("")
        self.meme_text_label.setStyleSheet("font-size: 13px; color: #333;")
        info_layout.addWidget(self.meme_text_label, 1)

        self.save_btn = QPushButton("💾 保存")
        self.save_btn.setEnabled(False)
        self.save_btn.setMinimumHeight(35)
        self.save_btn.setCursor(Qt.PointingHandCursor)
        info_layout.addWidget(self.save_btn)

        result_layout.addLayout(info_layout)
        left_panel.addWidget(result_group)

        main_layout.addLayout(left_panel, 3)

        # ====== 右侧：参数面板 ======
        right_panel = QVBoxLayout()

        # 文案风格
        style_group = QGroupBox("✍️ 文案风格")
        style_layout = QVBoxLayout(style_group)

        self.style_combo = QComboBox()
        self.style_combo.addItems(["沙雕", "文艺", "毒舌", "温馨"])
        self.style_combo.setCurrentText("沙雕")
        style_layout.addWidget(self.style_combo)

        # 风格预览
        self.style_preview = QLabel()
        self.style_preview.setWordWrap(True)
        self.style_preview.setStyleSheet("color: #888; font-size: 11px; padding: 4px;")
        self._update_style_preview()
        style_layout.addWidget(self.style_preview)

        right_panel.addWidget(style_group)

        # 配文位置
        position_group = QGroupBox("📍 配文位置")
        position_layout = QHBoxLayout(position_group)
        self.position_group = QButtonGroup()

        for i, pos in enumerate(["顶部", "居中", "底部"]):
            radio = QRadioButton(pos)
            if pos == "底部":
                radio.setChecked(True)
            self.position_group.addButton(radio, i)
            position_layout.addWidget(radio)

        right_panel.addWidget(position_group)

        # 模板选择
        template_group = QGroupBox("🎭 预设模板")
        template_layout = QVBoxLayout(template_group)
        self.template_combo = QComboBox()
        self.template_combo.addItems(["自定义", "经典白字（Classic）", "冲击黄字（Impact）", "极简风（Minimal）", "戏剧红字（Dramatic）"])
        template_layout.addWidget(self.template_combo)
        right_panel.addWidget(template_group)

        # 字体大小
        font_group = QGroupBox("🔤 字体大小")
        font_layout = QHBoxLayout(font_group)
        self.font_slider = QSlider(Qt.Horizontal)
        self.font_slider.setRange(20, 60)
        self.font_slider.setValue(36)
        self.font_value_label = QLabel("36")
        self.font_value_label.setMinimumWidth(30)
        font_layout.addWidget(self.font_slider)
        font_layout.addWidget(self.font_value_label)
        right_panel.addWidget(font_group)

        # 输出尺寸
        size_group = QGroupBox("📐 输出尺寸")
        size_layout = QHBoxLayout(size_group)
        self.size_combo = QComboBox()
        self.size_combo.addItems(["256x256", "512x512", "640x640", "1024x1024"])
        self.size_combo.setCurrentText("512x512")
        size_layout.addWidget(self.size_combo)
        right_panel.addWidget(size_group)

        # 遮罩透明度
        overlay_group = QGroupBox("🌫 遮罩透明度")
        overlay_layout = QHBoxLayout(overlay_group)
        self.overlay_slider = QSlider(Qt.Horizontal)
        self.overlay_slider.setRange(0, 100)
        self.overlay_slider.setValue(30)
        self.overlay_value_label = QLabel("0.3")
        self.overlay_value_label.setMinimumWidth(30)
        overlay_layout.addWidget(self.overlay_slider)
        overlay_layout.addWidget(self.overlay_value_label)
        right_panel.addWidget(overlay_group)

        # 最大文案长度
        length_group = QGroupBox("📏 最大文案长度")
        length_layout = QHBoxLayout(length_group)
        self.length_spin = QSpinBox()
        self.length_spin.setRange(10, 50)
        self.length_spin.setValue(20)
        length_layout.addWidget(self.length_spin)
        right_panel.addWidget(length_group)

        # 自定义配文
        custom_group = QGroupBox("📝 自定义配文（可选）")
        custom_layout = QVBoxLayout(custom_group)
        self.custom_text_edit = QTextEdit()
        self.custom_text_edit.setPlaceholderText("留空则由AI自动生成配文...")
        self.custom_text_edit.setMaximumHeight(60)
        custom_layout.addWidget(self.custom_text_edit)
        right_panel.addWidget(custom_group)

        # 生成按钮
        self.generate_btn = QPushButton("🚀 一键生成表情包")
        self.generate_btn.setMinimumHeight(55)
        self.generate_btn.setCursor(Qt.PointingHandCursor)
        self.generate_btn.setStyleSheet(
            "QPushButton { background-color: #4A90D9; color: white; "
            "font-size: 18px; font-weight: bold; border-radius: 8px; }"
            "QPushButton:hover { background-color: #357ABD; }"
            "QPushButton:pressed { background-color: #2D6DA3; }"
            "QPushButton:disabled { background-color: #B0C4DE; }"
        )
        self.generate_btn.setEnabled(False)
        right_panel.addWidget(self.generate_btn)

        right_panel.addStretch()

        # 开发者信息
        dev_label = QLabel(f"开发者：{DEVELOPER} | 学号：{STUDENT_ID}")
        dev_label.setStyleSheet("color: #aaa; font-size: 11px;")
        dev_label.setAlignment(Qt.AlignCenter)
        right_panel.addWidget(dev_label)

        main_layout.addLayout(right_panel, 2)

        # 状态栏
        self.statusBar().showMessage("就绪")

    def _connect_signals(self):
        """连接信号与槽"""
        self.upload_btn.clicked.connect(self._on_upload)
        self.clear_btn.clicked.connect(self._on_clear)
        self.generate_btn.clicked.connect(self._on_generate)
        self.save_btn.clicked.connect(self._on_save)

        self.font_slider.valueChanged.connect(
            lambda v: self.font_value_label.setText(str(v))
        )
        self.overlay_slider.valueChanged.connect(
            lambda v: self.overlay_value_label.setText(f"{v/100:.1f}")
        )
        self.style_combo.currentTextChanged.connect(self._update_style_preview)
        self.template_combo.currentIndexChanged.connect(self._on_template_changed)

    def _on_upload(self):
        """上传图片"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择照片", "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        if file_path:
            self.current_image_path = file_path
            pixmap = QPixmap(file_path)
            self.original_label.setPixmap(
                pixmap.scaled(380, 280, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
            self.original_label.setStyleSheet(
                "QLabel { background-color: #f5f5f5; border: 2px solid #4A90D9; "
                "border-radius: 8px; }"
            )
            self.generate_btn.setEnabled(True)
            self.face_info_label.setText("✅ 照片已加载，点击「一键生成」开始")
            self.statusBar().showMessage(f"已加载: {os.path.basename(file_path)}")

    def _on_clear(self):
        """清除当前图片和结果"""
        self.current_image_path = None
        self.current_meme_path = None
        self.original_label.setText("点击下方按钮上传照片\n支持 JPG / PNG / BMP 格式")
        self.original_label.setStyleSheet(
            "QLabel { background-color: #f0f0f0; border: 2px dashed #ccc; "
            "border-radius: 8px; font-size: 14px; color: #888; }"
        )
        self.result_label.setText("等待生成...")
        self.result_label.setStyleSheet(
            "QLabel { background-color: #fafafa; border: 2px solid #e0e0e0; "
            "border-radius: 8px; font-size: 14px; color: #aaa; }"
        )
        self.face_info_label.setText("尚未检测到人脸")
        self.meme_text_label.setText("")
        self.generate_btn.setEnabled(False)
        self.save_btn.setEnabled(False)
        self.statusBar().showMessage("已清除")

    def _on_generate(self):
        """开始生成表情包"""
        if not self.current_image_path:
            QMessageBox.warning(self, "提示", "请先上传照片！")
            return

        if self.generate_thread and self.generate_thread.isRunning():
            return

        # 收集参数
        params = self._collect_params()

        # 禁用按钮
        self.generate_btn.setEnabled(False)
        self.generate_btn.setText("⏳ 生成中...")
        self.statusBar().showMessage("正在生成表情包...")

        # 启动后台线程
        self.generate_thread = GenerateThread(params)
        self.generate_thread.progress.connect(self._on_progress)
        self.generate_thread.finished.connect(self._on_generate_finished)
        self.generate_thread.start()

    def _collect_params(self) -> dict:
        """从界面收集所有参数"""
        # 配文位置
        pos_map = {0: "top", 1: "center", 2: "bottom"}
        position = pos_map.get(self.position_group.checkedId(), "bottom")

        # 输出尺寸
        size_text = self.size_combo.currentText()
        width = height = int(size_text.split("x")[0])

        # 模板
        template_map = {0: None, 1: "classic", 2: "impact", 3: "minimal", 4: "dramatic"}
        template = template_map.get(self.template_combo.currentIndex())

        # 自定义配文
        custom_text = self.custom_text_edit.toPlainText().strip() or None

        params = {
            "image_path": self.current_image_path,
            "style": self.style_combo.currentText(),
            "max_text_length": self.length_spin.value(),
            "width": width,
            "height": height,
            "font_size": self.font_slider.value(),
            "text_position": position,
            "text_color": (255, 255, 255),
            "stroke_color": (0, 0, 0),
            "bg_overlay": self.overlay_slider.value() / 100.0,
            "template": template,
            "custom_text": custom_text
        }

        return params

    def _on_progress(self, step_name: str, percent: int):
        """更新进度"""
        self.statusBar().showMessage(f"{step_name}... {percent}%")

    def _on_generate_finished(self, result: dict):
        """生成完成回调"""
        self.generate_btn.setEnabled(True)
        self.generate_btn.setText("🚀 一键生成表情包")

        if result["success"]:
            # 显示结果图片
            output_path = result["output_path"]
            self.current_meme_path = output_path
            pixmap = QPixmap(output_path)
            self.result_label.setPixmap(
                pixmap.scaled(380, 280, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
            self.result_label.setStyleSheet(
                "QLabel { background-color: #f0fff0; border: 2px solid #4CAF50; "
                "border-radius: 8px; }"
            )

            # 显示信息
            self.face_info_label.setText(
                f"🎭 表情：{result['expression_desc']} | 👤 人脸数：{result['face_count']}"
            )

            # 判断是否使用了模板文案（AI不可用时的兜底）
            is_fallback = result.get("is_fallback", False)
            style_display = result.get("style", "")
            if is_fallback:
                style_display += " [模板模式 - AI未开通]"
                self.meme_text_label.setStyleSheet(
                    "font-size: 13px; color: #E65100;"  # 橙色提示
                )
            else:
                self.meme_text_label.setStyleSheet(
                    "font-size: 13px; color: #333;"
                )

            self.meme_text_label.setText(
                f"💬 配文：「{result['text']}」 | 风格：{style_display}"
            )
            self.save_btn.setEnabled(True)

            steps = result.get("steps", {})
            total_time = steps.get("total", 0)
            hint = " (使用内置模板)" if is_fallback else ""
            self.statusBar().showMessage(
                f"✅ 生成完成{hint}！耗时 {total_time}s | 保存至: {output_path}"
            )
        else:
            QMessageBox.critical(self, "生成失败", result.get("error", "未知错误"))
            self.statusBar().showMessage("❌ 生成失败")

    def _on_save(self):
        """保存结果"""
        if not self.current_meme_path:
            return

        save_path, _ = QFileDialog.getSaveFileName(
            self, "保存表情包", os.path.basename(self.current_meme_path),
            "PNG图片 (*.png);;JPEG图片 (*.jpg)"
        )
        if save_path:
            import shutil
            shutil.copy2(self.current_meme_path, save_path)
            self.statusBar().showMessage(f"✅ 已保存至: {save_path}")
            QMessageBox.information(self, "保存成功", f"表情包已保存至:\n{save_path}")

    def _on_template_changed(self, index):
        """模板切换时，禁用部分自定义参数"""
        is_custom = (index == 0)
        self.font_slider.setEnabled(is_custom)
        self.overlay_slider.setEnabled(is_custom)
        # 位置选项也受模板影响
        for btn in self.position_group.buttons():
            btn.setEnabled(is_custom)

    def _update_style_preview(self):
        """更新风格预览文字"""
        from config.prompts import STYLE_CONFIG
        style = self.style_combo.currentText()
        conf = STYLE_CONFIG.get(style, {})
        self.style_preview.setText(
            f"人设：{conf.get('persona', '')}\n"
            f"语气：{conf.get('tone', '')}\n"
            f"示例：「{conf.get('example', '')}」"
        )

    def _get_stylesheet(self) -> str:
        """全局样式表"""
        return """
            QMainWindow { background-color: #fafbfc; }
            QGroupBox {
                font-weight: bold; font-size: 13px;
                border: 1px solid #ddd; border-radius: 6px;
                margin-top: 10px; padding-top: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px; padding: 0 5px;
            }
            QPushButton {
                background-color: #fff; border: 1px solid #ddd;
                border-radius: 6px; padding: 6px 12px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #f0f0f0; }
            QComboBox {
                border: 1px solid #ddd; border-radius: 4px;
                padding: 4px 8px; font-size: 13px;
            }
            QSlider::groove:horizontal {
                height: 6px; background: #ddd; border-radius: 3px;
            }
            QSlider::handle:horizontal {
                width: 16px; height: 16px; margin: -5px 0;
                background: #4A90D9; border-radius: 8px;
            }
            QStatusBar { font-size: 12px; color: #666; }
        """
