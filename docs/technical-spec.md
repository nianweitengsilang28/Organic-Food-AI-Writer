# 技术规范

## 1. 技术栈

| 层级 | 技术 | 版本要求 | 用途 |
|------|------|----------|------|
| 语言 | Python | ≥ 3.9 | 主开发语言 |
| Web 框架 | Streamlit | ≥ 1.28.0 | 前端 UI + 后端逻辑 |
| AI SDK | openai | ≥ 1.0.0 | 调用 DeepSeek API（兼容 OpenAI 格式） |
| 数据库 | sqlite3 | 标准库 | SQLite 本地数据存储 |
| 环境管理 | python-dotenv | ≥ 1.0.0 | 管理 API Key 等敏感配置 |

## 2. 项目结构

```
slogan_generator/
├── app.py                  # 主程序入口（全部业务逻辑）
├── requirements.txt        # Python 依赖清单
├── .env.example            # 环境变量模板（可提交 Git）
├── .env                    # 实际环境变量（不提交 Git）
├── .gitignore              # Git 忽略规则
├── AGENTS.md               # AI 助手配置说明
├── CLAUDE.md               # Claude Code 工作指引
├── .streamlit/
│   └── config.toml         # Streamlit 主题与运行配置
├── docs/                   # 项目文档
│   ├── requirements.md     # 需求文档
│   ├── technical-spec.md   # 技术规范（本文件）
│   ├── design-spec.md      # 设计规范
│   ├── api.md              # API 集成规范
│   ├── database.md         # 数据存储规范
│   ├── development-plan.md # 开发计划与步骤
│   └── api-guide.md        # API Key 获取指引
├── schema.sql              # 数据库建表脚本
└── slogan.db               # SQLite 数据库（运行时自动生成，不提交 Git）
```

## 3. AI 调用规范

### 3.1 模型选择

- **生产模型**：`deepseek-chat`
- **选择理由**：成本低、响应快、中文能力强，适合生成营销文案

### 3.2 调用参数

| 参数 | 值 | 说明 |
|------|-----|------|
| model | `deepseek-chat` | 模型 ID |
| base_url | `https://api.deepseek.com` | DeepSeek API 地址 |
| max_tokens | 500 | 3 条卖点 + 5 个标签约需 200-400 tokens |
| temperature | 0.7 | 适度创意，保证文案多样性 |
| messages | system + user | 兼容 OpenAI Chat Completions 格式 |

### 3.3 返回格式

AI 必须返回严格的 JSON，不允许额外文字：

```json
{
    "slogans": ["卖点1", "卖点2", "卖点3"],
    "tags": ["标签1", "标签2", "标签3", "标签4", "标签5"]
}
```

### 3.4 容错策略

1. 首层：直接 `json.loads()` 解析
2. 备用层：正则提取 `{...}` 后再解析（处理 markdown 代码块包裹情况）
3. 兜底层：抛出 `ValueError`，界面显示友好提示，建议重试

## 4. 数据存储规范

详见 [docs/database.md](database.md)。

### 4.1 存储引擎

SQLite（Python 标准库，无需额外依赖），数据文件 `slogan.db`。

### 4.2 表结构

```sql
CREATE TABLE history (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp  TEXT NOT NULL,
    description TEXT NOT NULL,
    slogans    TEXT NOT NULL,  -- JSON 数组
    tags       TEXT NOT NULL   -- JSON 数组
);
```

### 4.3 自动迁移

旧版 `history.json` 数据在首次启动时自动迁移至 SQLite。

### 4.4 Session State（运行时状态）

| 变量 | 类型 | 说明 |
|------|------|------|
| `history` | list | 历史记录列表（从 SQLite 加载） |
| `current_result` | dict / None | 当前展示的生成结果 |
| `current_description` | str | 当前结果对应的产品描述 |

## 5. 错误处理规范

| 异常类型 | 处理方式 |
|----------|----------|
| HTTP 401 / 认证失败 | "API Key 无效，请检查 .env 配置" |
| HTTP 429 / 频率限制 | "请求频率超限，请稍后重试" |
| HTTP 5xx / 服务异常 | "API 服务异常，请稍后重试" |
| `json.JSONDecodeError` | "AI 返回格式异常，请重试" |
| API Key 未配置 | 页面显示获取 Key 的图文步骤 |
| 网络异常 | "网络连接失败，请检查网络后重试" |

## 6. 编码规范

- 文件编码：UTF-8
- 缩进：4 空格
- 注释语言：中文
- 变量命名：`snake_case`
- 函数命名：`snake_case`，动词开头
- 常量命名：`UPPER_CASE`
