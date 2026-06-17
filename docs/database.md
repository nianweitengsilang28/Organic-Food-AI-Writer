# 数据存储规范

## 1. 概述

采用 **SQLite** 作为数据存储引擎。Python 标准库自带，无需安装额外依赖，数据存储为单个 `.db` 文件。

| 层级 | 技术 | 生命周期 | 用途 |
|------|------|----------|------|
| 持久层 | SQLite (`slogan.db`) | 永久（文件系统） | 历史记录跨会话保存 |
| 会话层 | `st.session_state` | 单次运行 | 当前页面状态保持 |

## 2. 数据库文件

| 属性 | 值 |
|------|-----|
| 建表脚本 | 项目根目录 `schema.sql` |
| 数据文件 | 项目根目录 `slogan.db` |
| 引擎 | SQLite 3 |
| 编码 | UTF-8 |
| 并发 | 单连接（本地单用户） |

## 3. 数据模型

### 3.1 表结构：`history`

```sql
CREATE TABLE IF NOT EXISTS history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp   TEXT    NOT NULL,    -- 生成时间 "YYYY-MM-DD HH:MM:SS"
    description TEXT    NOT NULL,    -- 用户输入的原始产品描述
    slogans     TEXT    NOT NULL,    -- JSON 数组 ["卖点1", "卖点2", "卖点3"]
    tags        TEXT    NOT NULL     -- JSON 数组 ["标签1", "标签2", ...]
);
```

### 3.2 字段说明

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `id` | INTEGER | 自增主键 | `1` |
| `timestamp` | TEXT | 生成时间 | `"2026-06-17 14:30:00"` |
| `description` | TEXT | 产品描述原文 | `"有机草莓，无农药..."` |
| `slogans` | TEXT | 卖点 JSON 数组 | `'["卖点1","卖点2","卖点3"]'` |
| `tags` | TEXT | 标签 JSON 数组 | `'["标签1","标签2","标签3","标签4","标签5"]'` |

### 3.3 应用层数据结构

查询结果转换为兼容旧版 JSON 格式：

```python
{
    "timestamp": "2026-06-17 14:30:00",
    "description": "有机草莓，无农药...",
    "result": {
        "slogans": ["卖点1", "卖点2", "卖点3"],
        "tags": ["标签1", "标签2", "标签3", "标签4", "标签5"]
    }
}
```

## 4. 数据库操作

### 4.1 初始化

```python
def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp  TEXT NOT NULL,
            description TEXT NOT NULL,
            slogans    TEXT NOT NULL,
            tags       TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
```

应用每次启动时调用一次 `init_db()`。

### 4.2 读取全部

```sql
SELECT timestamp, description, slogans, tags
FROM history
ORDER BY id DESC
```

返回按时间倒序排列的所有记录。

### 4.3 插入新记录

```sql
INSERT INTO history (timestamp, description, slogans, tags)
VALUES (?, ?, ?, ?)
```

使用参数化查询防止注入。写数据库与写 `st.session_state` 同步进行。

### 4.4 清空

```sql
DELETE FROM history
```

同时清空 `st.session_state.history`。

## 5. 数据迁移

### 5.1 自动迁移逻辑

应用启动时自动检测是否存在旧版 `history.json`：

```
启动 → 检查 history.json 是否存在？
  ├─ 否 → 正常启动
  └─ 是 → 数据库是否已有数据？
            ├─ 是 → 删除旧 JSON 文件
            └─ 否 → 将 JSON 数据逐条 INSERT 到数据库
                    → 验证迁移成功
                    → 删除旧 JSON 文件
                    → 弹出 Toast 提示用户
```

### 5.2 迁移代码

```python
def _migrate_json_if_exists():
    json_path = "history.json"
    if not os.path.exists(json_path):
        return
    # 读取旧数据 → 检查数据库是否为空 → INSERT → 删旧文件
```

迁移失败不阻塞应用启动。

## 6. 异常处理

| 场景 | 策略 |
|------|------|
| 数据库文件不存在 | `init_db()` 自动创建 |
| 表不存在 | `CREATE TABLE IF NOT EXISTS` |
| 读取失败 | `load_history()` 返回空列表 `[]` |
| 写入失败 | 静默失败，不影响 AI 生成主功能 |
| 旧 JSON 损坏 | 跳过迁移，不影响新数据库使用 |

## 7. 会话层：st.session_state

| 变量名 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `history` | list[dict] | `load_history()` | 从数据库加载 |
| `current_result` | dict \| None | `None` | 当前展示的生成结果 |
| `current_description` | str | `""` | 当前结果对应的产品描述 |

## 8. 状态流转

```
应用启动 → init_db() → load_history() → Session State 初始化
    ↓
用户输入 → 点击生成 → API 成功
    ↓
st.session_state 更新 + INSERT 数据库 + st.rerun()
    ↓
页面刷新 → 展示结果 + 侧边栏展示历史
    ↓
用户清空历史 → DELETE 数据库 + 清空 session_state + st.rerun()
```

## 9. 数据容量

| 指标 | 估算值 |
|------|--------|
| 单条记录 | ≈ 1 KB |
| 1000 条 | ≈ 1 MB |
| SQLite 单文件上限 | 140 TB |

无需主动清理，足以满足本地使用。
