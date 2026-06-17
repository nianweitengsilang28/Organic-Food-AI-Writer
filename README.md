# 🌱 有机农产品 AI 卖点生成器

> Organic Food AI Writer — 输入农产品描述，AI 自动生成营销卖点和热门标签。

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.58+-red.svg)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/SQLite-3-green.svg)](https://www.sqlite.org/)
[![DeepSeek](https://img.shields.io/badge/AI-DeepSeek--Chat-purple.svg)](https://platform.deepseek.com/)

## ✨ 功能

- 🤖 **AI 智能生成** — 输入产品描述，自动生成 3 条营销卖点 + 5 个热门标签
- 📋 **一键复制** — 逐条复制或一键复制全部内容
- 📥 **导出文本** — 生成结果导出为 `.txt` 文件
- 📚 **历史记录** — SQLite 持久化存储，刷新不丢失
- ✏️ **完整 CRUD** — 增删查改、重用历史记录、编辑描述
- 🎨 **浅绿主题** — 简洁直观，匹配有机农产品调性
- 🇨🇳 **全中文** — 界面中文 + DeepSeek 中文优化模型

## 🚀 快速开始

### 1. 环境要求

- Python 3.9 或更高版本
- Windows / macOS / Linux

### 2. 安装

```bash
# 克隆项目
git clone https://github.com/nianweitengsilang28/Organic-Food-AI-Writer.git
cd Organic-Food-AI-Writer

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置 API Key

1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com) 注册并获取 API Key
2. 在项目根目录创建 `.env` 文件：

```
DEEPSEEK_API_KEY=sk-你的密钥
```

> 也可参考 `.env.example` 文件模板。

### 4. 启动

```bash
streamlit run app.py
```

浏览器自动打开 `http://localhost:8501`，开始使用！

## 📖 使用示例

```
输入：有机种植的新鲜草莓，无农药无激素，口感香甜多汁，
      果肉饱满，产地云南高山地区

输出：
  📝 营销卖点
    1. 源自云南高山，每一颗都是自然有机馈赠
    2. 无农药无激素，香甜多汁的安心草莓
    3. 当天采摘，从枝头到舌尖的极致新鲜

  🏷️ 产品标签
    #有机草莓  #高山种植  #无农药  #新鲜水果  #云南特产
```

## 📁 项目结构

```
Organic-Food-AI-Writer/
├── app.py                  # 主程序
├── schema.sql              # 数据库建表脚本
├── slogan.db               # SQLite 数据库（自动生成）
├── requirements.txt        # 依赖清单
├── .env.example            # API Key 配置模板
├── .gitignore
├── README.md
├── CLAUDE.md               # Claude Code 工作指引
├── AGENTS.md               # AI 助手项目说明
├── .streamlit/
│   └── config.toml         # 浅绿色主题配置
└── docs/
    ├── requirements.md     # 需求文档
    ├── technical-spec.md   # 技术规范
    ├── design-spec.md      # 设计规范
    ├── api.md              # API 集成规范
    ├── database.md         # 数据存储规范
    ├── development-plan.md # 开发计划
    └── api-guide.md        # Key 获取教程
```

## 🛠 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.9+ | 主语言 |
| Streamlit | Web UI 框架 |
| DeepSeek API | AI 文案生成 |
| SQLite | 本地数据存储 |
| OpenAI SDK | API 调用（兼容格式） |

## 📚 文档

完整开发文档在 [`docs/`](docs/) 目录，入口见 [`CLAUDE.md`](CLAUDE.md)。

## 🤝 贡献

欢迎提 Issue 和 PR！

## 📄 许可

MIT License
