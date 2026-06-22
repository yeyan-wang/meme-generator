# 智能表情包生成器

基于百度AI开放平台的智能表情包生成工具，实现「人脸检测 → AI配文 → 表情包合成」全流程自动化。

## 功能特点

- 🔍 **人脸检测与表情识别**：基于百度AI人脸检测API，自动识别7种表情
- 🤖 **AI智能配文**：调用千帆ERNIE-Bot大模型，根据表情自动生成搞笑配文
- 🎨 **4种文案风格**：沙雕 / 文艺 / 毒舌 / 温馨
- 📝 **4种排版模板**：顶部/底部/居中/上下双排
- 🔄 **三通道降级架构**：千帆SDK → 百度AI Workshop → 本地模板fallback
- 🖥️ **PyQt5图形界面**：直观易用，全参数可调

## 技术栈

- Python 3.11
- PyQt5（GUI界面）
- 百度AI开放平台（人脸检测API）
- 百度千帆大模型平台（ERNIE-Bot文本生成）
- Pillow（图像处理）
- qianfan SDK

## 项目结构

```
meme_generator/
├── main.py                 # 程序入口
├── requirements.txt        # 依赖清单
├── README.md
├── config/
│   ├── settings.py.template # 配置模板（需复制为settings.py）
│   └── prompts.py          # Prompt模板
├── api/
│   ├── baidu_token.py      # 百度鉴权
│   ├── face_client.py      # 人脸检测
│   └── ernie_client.py     # ERNIE文本生成（三通道）
├── core/
│   ├── expression.py       # 表情分析
│   ├── text_generator.py   # 配文生成
│   ├── meme_composer.py    # 表情包合成
│   └── pipeline.py         # 流水线
├── gui/
│   └── main_window.py      # PyQt5主窗口
└── output/                 # 输出目录
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

```bash
# 复制配置模板
cp config/settings.py.template config/settings.py
```

编辑 `config/settings.py`，填入你的百度AI平台密钥和千帆平台密钥：

- 百度AI平台：https://console.bce.baidu.com/
- 千帆大模型平台：https://qianfan.cloud.baidu.com/

### 3. 运行程序

```bash
python main.py
```

## 创新点

1. **表情驱动文案生成闭环**：人脸表情 → AI理解 → 风格化配文 → 合成表情包
2. **三通道降级架构**：确保在任何网络环境下都能生成表情包
3. **全参数可调**：字体大小、位置、风格、字数等均可自定义
4. **本地模板兜底**：9种表情 × 4种风格 = 36+条本地备选文案

## 作者

- **吴楚勃** - 广州华商学院 创新班
- 学号：423830213

## 许可证

MIT License
