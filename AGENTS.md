# 项目：AI 有机卖点生成器 (SloganGenerator)

## 1. 项目目标
一个 Streamlit 网页应用，用户输入农产品描述，AI 返回营销卖点和标签。

## 2. 技术栈
- Python 3.9+
- Streamlit（前端 UI 框架）
- DeepSeek API（openai SDK 调用）
- python-dotenv（管理环境变量）

## 3. 运行指令
- 安装依赖：`pip install -r requirements.txt`
- 启动项目：`streamlit run app.py`
- 浏览器访问：`http://localhost:8501`

## 4. AI 调用规范
- 模型：`deepseek-chat`（成本低、响应快、中文能力强）
- 返回格式：必须是合法 JSON，包含 `slogans`（3 条数组）和 `tags`（5 条数组）
- 异常处理：分类处理认证错误、限流错误、服务端错误、格式错误，界面显示友好中文提示

## 5. 界面要求（Streamlit）
- 标题：🌱 有机农产品 AI 卖点生成器
- 设计主色调：浅绿色（`#4CAF50`）
- 一个大文本框用于输入产品描述
- 一个居中「生成卖点」按钮
- 生成成功后，分两列展示「卖点」和「标签」
- 每条内容旁有复制按钮，底部有「复制全部」和「导出文本」按钮
- 侧边栏展示历史记录，支持回看和清空

## 6. 文档体系
所有开发标准文档位于 `docs/` 目录：
- `requirements.md`（需求）→ `technical-spec.md`（技术）→ `design-spec.md`（设计）
- `api.md`（API 规范）→ `database.md`（数据规范）→ `api-guide.md`（Key 教程）
- 详见 `CLAUDE.md` 的完整文档索引。
