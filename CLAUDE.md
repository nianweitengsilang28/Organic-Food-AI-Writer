# CLAUDE.md — Claude Code 工作指引

## 项目概要

🌱 **有机农产品 AI 卖点生成器** — 基于 Streamlit 的本地 Web 应用，用户输入农产品描述，Claude API 自动生成营销卖点和标签。

## 文档索引

本项目所有标准文档位于 `docs/` 目录。开发前务必先查阅对应文档：

| 文档 | 路径 | 用途 |
|------|------|------|
| 需求文档 | [docs/requirements.md](docs/requirements.md) | 功能需求、用户故事、约束条件 |
| 技术规范 | [docs/technical-spec.md](docs/technical-spec.md) | 技术栈、项目结构、API 规范、错误处理 |
| 设计规范 | [docs/design-spec.md](docs/design-spec.md) | 色彩、字体、布局、交互规范 |
| 开发计划 | [docs/development-plan.md](docs/development-plan.md) | 分阶段执行步骤、版本记录 |
| API 规范 | [docs/api.md](docs/api.md) | API 端点、请求/响应格式、容错、错误码 |
| 数据规范 | [docs/database.md](docs/database.md) | 数据模型、存储策略、状态流转 |
| API 指引 | [docs/api-guide.md](docs/api-guide.md) | 面向用户的 Key 获取教程 |

## 工作原则

### 1. 分步执行
- 每次只完成一个阶段或一个功能点
- 完成 → 验证 → 确认无误 → 才进入下一步
- 不要一口气做大量修改

### 2. 改动前先读
- 修改代码前，先阅读 [docs/technical-spec.md](docs/technical-spec.md)
- 修改 UI 前，先阅读 [docs/design-spec.md](docs/design-spec.md)
- 新增功能前，先阅读 [docs/requirements.md](docs/requirements.md)

### 3. 保持一致性
- 所有 UI 文字使用**中文**
- 颜色遵循 [docs/design-spec.md §2](docs/design-spec.md) 的色彩系统
- API 调用遵循 [docs/technical-spec.md §3](docs/technical-spec.md) 的调用规范
- 错误处理遵循 [docs/technical-spec.md §5](docs/technical-spec.md) 的分类处理

### 4. 验证闭环
- 代码修改后运行 `streamlit run app.py` 验证
- 功能变更后更新 [docs/development-plan.md](docs/development-plan.md) 的版本记录
- 发现设计偏差时同步更新对应规范文档

## 关键文件

| 文件 | 角色 | 修改原则 |
|------|------|----------|
| `app.py` | 主程序，唯一业务代码文件 | 保持单文件，新增功能加在对应区域 |
| `.streamlit/config.toml` | 主题配置 | 只改色彩/字体，不添加运行参数 |
| `requirements.txt` | 依赖清单 | 新增依赖需同步更新此文件 |
| `.env.example` | 配置模板 | 新增环境变量需同步更新 |

## 开发速查

### 启动项目
```bash
streamlit run app.py
```

### 依赖安装
```bash
pip install -r requirements.txt
```

### 当前模型
```
deepseek-chat
```

### API 返回格式
```json
{"slogans": ["...", "...", "..."], "tags": ["...", "...", "...", "...", "..."]}
```

## 禁止事项

- ❌ 不要随意引入新的第三方依赖（保持简洁）
- ❌ 不要修改 `SYSTEM_PROMPT` 而不更新技术规范文档
- ❌ 不要硬编码 API Key（必须通过 .env 读取）
- ❌ 不要拆分 app.py 为多个文件（除非在开发计划中明确规划）
- ❌ 不要在未读设计规范的情况下调整 UI 样式
