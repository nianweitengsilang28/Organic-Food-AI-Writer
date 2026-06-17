# API 集成规范

## 1. 服务信息

| 项目 | 值 |
|------|-----|
| 服务商 | DeepSeek |
| 平台地址 | https://platform.deepseek.com |
| API 地址 | `https://api.deepseek.com` |
| SDK | `openai` (Python) |
| 模型 | `deepseek-chat` |
| 认证方式 | API Key（Bearer Token） |

## 2. 请求格式

### 2.1 SDK 调用

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx",
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-chat",
    max_tokens=500,
    temperature=0.7,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ],
)
```

### 2.2 参数说明

| 参数 | 类型 | 值 | 说明 |
|------|------|-----|------|
| `model` | str | `deepseek-chat` | 对话模型 |
| `max_tokens` | int | 500 | 最大输出 token 数 |
| `temperature` | float | 0.7 | 创意度（0=保守，1=随机） |
| `messages` | list | system + user | 对话消息列表 |

### 2.3 System Prompt

```
你是一位资深的有机农产品营销专家。你的任务是根据用户提供的产品描述，
创作精准的营销卖点和搜索标签。

创作要求：
1. 卖点要突出产品的独特优势（健康、口感、产地、种植方式等）
2. 每条卖点 10-25 个字，朗朗上口，能打动消费者
3. 标签要简短（2-8 个字），适合电商平台搜索使用
4. 语言风格：亲切自然，有温度

你必须严格返回以下 JSON 格式，不要添加任何解释文字：

{"slogans": ["卖点1", "卖点2", "卖点3"], "tags": ["标签1", "标签2", "标签3", "标签4", "标签5"]}
```

### 2.4 User Message 模板

```
请为以下农产品生成营销卖点和标签：

{用户输入的产品描述}
```

## 3. 响应格式

### 3.1 原始响应

```json
{
    "id": "chatcmpl-xxx",
    "object": "chat.completion",
    "created": 1712345678,
    "model": "deepseek-chat",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "{\"slogans\":[...],\"tags\":[...]}"
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 150,
        "completion_tokens": 120,
        "total_tokens": 270
    }
}
```

### 3.2 提取路径

```python
response_text = response.choices[0].message.content
```

### 3.3 解析后的业务数据

```json
{
    "slogans": ["卖点1", "卖点2", "卖点3"],
    "tags": ["标签1", "标签2", "标签3", "标签4", "标签5"]
}
```

## 4. 容错策略

```
第 1 层：json.loads() 直接解析
   ↓ 失败
第 2 层：正则 /{[\s\S]*}/ 提取 JSON 块，再次解析
   ↓ 失败
第 3 层：抛出 ValueError → 界面显示"请重试"
```

## 5. 错误码与处理

| 状态码 | 错误类型 | 匹配关键词 | 用户提示 |
|--------|----------|------------|----------|
| 401 | 认证失败 | `401` / `Unauthorized` / `Invalid API Key` | API Key 无效，请检查 .env 配置，格式应为 `sk-...` |
| 429 | 频率限制 | `429` / `Rate limit` | 请求频率超限，请稍等片刻后再试 |
| 500/503 | 服务异常 | `500` / `503` / `Service` | API 服务异常，请稍后重试 |
| — | 网络异常 | 连接超时 / DNS 失败 | 网络连接失败，请检查网络后重试 |
| — | JSON 解析失败 | `JSONDecodeError` | AI 返回格式异常，请点击按钮重试 |
| — | 缺少字段 | slogans 或 tags 为空 | AI 返回数据不完整，请重试 |

## 6. 速率限制

| 限制类型 | 值 | 说明 |
|----------|-----|------|
| 新账号 RPM | ~5 次/分钟 | 初期限制，随使用量提升 |
| 单次超时 | 30 秒 | 应用层超时设置 |

## 7. 成本估算

| 模型 | 输入价格 | 输出价格 | 单次生成成本 |
|------|----------|----------|-------------|
| deepseek-chat | ¥1 / 百万 token | ¥2 / 百万 token | ≈ ¥0.001 |

每次生成消耗约 200-400 token（含 prompt），成本几乎可忽略不计。
