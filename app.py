"""
🌱 有机农产品 AI 卖点生成器
一个简单的 Streamlit 网页应用，输入农产品描述，AI 自动生成营销卖点和标签。
"""

import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI
import json
import os
import re
import sqlite3
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# 初始化配置
# ============================================================

# 加载 .env 文件中的环境变量（API Key）
load_dotenv()

# Streamlit 页面设置
st.set_page_config(
    page_title="有机农产品 AI 卖点生成器",
    page_icon="🌱",
    layout="wide",
)

# ============================================================
# 常量定义
# ============================================================

MODEL = "deepseek-chat"  # DeepSeek 对话模型，成本低、响应快、中文能力强
DB_FILE = "slogan.db"                 # SQLite 数据库文件

# 告诉 AI 它的角色和输出格式
SYSTEM_PROMPT = """你是一位资深的有机农产品营销专家。你的任务是根据用户提供的产品描述，创作精准的营销卖点和搜索标签。

创作要求：
1. 卖点要突出产品的独特优势（健康、口感、产地、种植方式等）
2. 每条卖点 10-25 个字，朗朗上口，能打动消费者
3. 标签要简短（2-8 个字），适合电商平台搜索使用
4. 语言风格：亲切自然，有温度

你必须严格返回以下 JSON 格式，不要添加任何解释文字：

{"slogans": ["卖点1", "卖点2", "卖点3"], "tags": ["标签1", "标签2", "标签3", "标签4", "标签5"]}"""

# ============================================================
# 数据库管理（SQLite）
# ============================================================

def init_db():
    """初始化数据库，创建表结构"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp  TEXT    NOT NULL,
            description TEXT   NOT NULL,
            slogans    TEXT    NOT NULL,
            tags       TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def load_history():
    """从数据库加载全部历史记录（最新在前）"""
    # 旧 JSON 数据自动迁移
    _migrate_json_if_exists()
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, timestamp, description, slogans, tags FROM history ORDER BY id DESC"
        )
        rows = cursor.fetchall()
        conn.close()
        return [
            {
                "id": r[0],
                "timestamp": r[1],
                "description": r[2],
                "result": {
                    "slogans": json.loads(r[3]),
                    "tags": json.loads(r[4]),
                },
            }
            for r in rows
        ]
    except Exception:
        return []


def add_to_history(description, result):
    """插入一条新记录到数据库，返回带 id 的记录"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO history (timestamp, description, slogans, tags) VALUES (?, ?, ?, ?)",
            (
                timestamp,
                description,
                json.dumps(result["slogans"], ensure_ascii=False),
                json.dumps(result["tags"], ensure_ascii=False),
            ),
        )
        conn.commit()
        record_id = cursor.lastrowid
        conn.close()
        record = {
            "id": record_id,
            "timestamp": timestamp,
            "description": description,
            "result": result,
        }
        st.session_state.history.insert(0, record)  # 更新内存
    except Exception:
        # 写入失败时仍更新内存（不带 id），不阻塞主功能
        record = {
            "id": None,
            "timestamp": timestamp,
            "description": description,
            "result": result,
        }
        st.session_state.history.insert(0, record)


def clear_history():
    """清空全部历史记录"""
    st.session_state.history = []
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.execute("DELETE FROM history")
        conn.commit()
        conn.close()
    except Exception:
        pass


def delete_record(record_id):
    """删除单条历史记录"""
    if record_id is None:
        return
    # 从内存移除
    st.session_state.history = [
        r for r in st.session_state.history if r.get("id") != record_id
    ]
    # 从数据库移除
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.execute("DELETE FROM history WHERE id = ?", (record_id,))
        conn.commit()
        conn.close()
    except Exception:
        pass


def update_description(record_id, new_description):
    """修改某条记录的描述文字"""
    if record_id is None:
        return
    # 更新内存
    for r in st.session_state.history:
        if r.get("id") == record_id:
            r["description"] = new_description
            break
    # 更新数据库
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.execute(
            "UPDATE history SET description = ? WHERE id = ?",
            (new_description, record_id),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def _migrate_json_if_exists():
    """如果存在旧版 history.json，自动迁移到 SQLite（仅执行一次）"""
    json_path = "history.json"
    if not os.path.exists(json_path):
        return
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            old_data = json.load(f)
        if not isinstance(old_data, list) or len(old_data) == 0:
            os.remove(json_path)
            return
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM history"
        )
        if cursor.fetchone()[0] > 0:
            # 数据库已有数据，不再迁移
            conn.close()
            os.remove(json_path)
            return
        for item in old_data:
            cursor.execute(
                "INSERT INTO history (timestamp, description, slogans, tags) VALUES (?, ?, ?, ?)",
                (
                    item.get("timestamp", ""),
                    item.get("description", ""),
                    json.dumps(item.get("result", {}).get("slogans", []), ensure_ascii=False),
                    json.dumps(item.get("result", {}).get("tags", []), ensure_ascii=False),
                ),
            )
        conn.commit()
        conn.close()
        os.remove(json_path)  # 迁移成功，删除旧文件
        st.toast("📦 旧历史数据已自动迁移到数据库", icon="✅")
    except Exception:
        pass  # 迁移失败不阻塞启动


# ============================================================
# AI 调用
# ============================================================

def call_deepseek(description):
    """调用 DeepSeek API，让 AI 生成卖点和标签"""
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("未配置 API Key，请参考 .env.example 文件创建 .env 并填入你的 Key。")

    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    # 调用 DeepSeek API（兼容 OpenAI 格式）
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=500,
        temperature=0.7,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"请为以下农产品生成营销卖点和标签：\n\n{description}"},
        ],
    )

    # 获取 AI 返回的文本
    response_text = response.choices[0].message.content

    # 尝试解析 JSON
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        # AI 有时会在 JSON 外面包一层 markdown 代码块，尝试提取
        json_match = re.search(r"\{[\s\S]*\}", response_text)
        if json_match:
            try:
                result = json.loads(json_match.group())
            except json.JSONDecodeError:
                raise ValueError(
                    f"AI 返回的数据无法解析，请点击「生成卖点」重试。\n\n"
                    f"原始返回内容：\n{response_text[:300]}"
                )
        else:
            raise ValueError(
                f"AI 返回的数据无法解析，请点击「生成卖点」重试。\n\n"
                f"原始返回内容：\n{response_text[:300]}"
            )

    # 验证返回结构是否完整
    if "slogans" not in result or "tags" not in result:
        raise ValueError(
            f"AI 返回的数据不完整（缺少 slogans 或 tags 字段），请重试。\n\n"
            f"返回内容：\n{json.dumps(result, ensure_ascii=False, indent=2)}"
        )

    # 确保数量符合要求（3 条卖点 + 5 个标签）
    result["slogans"] = result["slogans"][:3]
    result["tags"] = result["tags"][:5]

    return result


# ============================================================
# UI 组件
# ============================================================

def make_copy_button(text, height=30):
    """创建一个带复制功能的按钮（使用 HTML + JavaScript）"""
    # 安全转义文本中的特殊字符，防止 JS 语法错误
    safe_text = text.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    html = f"""
    <button onclick="
        var btn = this;
        navigator.clipboard.writeText(`{safe_text}`).then(function() {{
            btn.textContent = '✅ 已复制';
            btn.style.background = '#66BB6A';
            setTimeout(function() {{
                btn.textContent = '📋 复制';
                btn.style.background = '#E8F5E9';
            }}, 1500);
        }}).catch(function() {{
            btn.textContent = '❌ 失败';
            setTimeout(function() {{ btn.textContent = '📋 复制'; }}, 1500);
        }});
    " style="
        background: #E8F5E9;
        border: 1px solid #4CAF50;
        color: #2E7D32;
        padding: 2px 12px;
        border-radius: 4px;
        cursor: pointer;
        font-size: 13px;
        transition: all 0.2s;
    ">📋 复制</button>
    """
    components.html(html, height=height)


def copy_all_button(result):
    """「复制全部内容」按钮 —— 一次性复制所有卖点和标签"""
    lines = ["【营销卖点】"]
    for i, s in enumerate(result["slogans"], 1):
        lines.append(f"{i}. {s}")
    lines.append("")
    lines.append("【产品标签】")
    lines.append("  ".join([f"#{t}" for t in result["tags"]]))

    all_text = "\n".join(lines)
    safe_text = all_text.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")

    html = f"""
    <button onclick="
        var btn = document.getElementById('copy-all-btn');
        navigator.clipboard.writeText(`{safe_text}`).then(function() {{
            btn.innerHTML = '✅ 已复制全部内容！';
            btn.style.background = '#66BB6A';
            setTimeout(function() {{
                btn.innerHTML = '📋 复制全部内容';
                btn.style.background = '#4CAF50';
            }}, 2000);
        }}).catch(function() {{
            btn.innerHTML = '❌ 复制失败，请手动选择文字复制';
            setTimeout(function() {{ btn.innerHTML = '📋 复制全部内容'; }}, 2000);
        }});
    " id="copy-all-btn" style="
        background: #4CAF50;
        color: white;
        border: none;
        padding: 10px 28px;
        border-radius: 6px;
        cursor: pointer;
        font-size: 15px;
        font-weight: bold;
        transition: all 0.2s;
        white-space: nowrap;
    ">📋 复制全部内容</button>
    """
    components.html(html, height=52)


def export_download_button(result, description):
    """导出为 .txt 文本文件并下载"""
    lines = [
        "🌱 有机农产品 AI 卖点生成结果",
        "=" * 45,
        "",
        f"产品描述：{description}",
        "",
        "【营销卖点】",
    ]
    for i, s in enumerate(result["slogans"], 1):
        lines.append(f"  {i}. {s}")
    lines.append("")
    lines.append("【产品标签】")
    lines.append("  ".join([f"#{t}" for t in result["tags"]]))
    lines.append("")
    lines.append("=" * 45)
    lines.append(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    text_content = "\n".join(lines)
    filename = f"农产品卖点_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    st.download_button(
        label="📥 导出为文本文件",
        data=text_content,
        file_name=filename,
        mime="text/plain",
    )


def display_result(result):
    """展示 AI 生成的结果（双列布局）"""
    st.markdown("---")
    st.subheader("📊 生成结果")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📝 营销卖点")
        for i, slogan in enumerate(result["slogans"], 1):
            st.markdown(
                f"""
            <div style="
                background: #F5FAF5;
                border-left: 4px solid #4CAF50;
                padding: 10px 14px;
                margin: 8px 0;
                border-radius: 4px;
                font-size: 15px;
                line-height: 1.6;
            ">
                <strong>{i}.</strong> {slogan}
            </div>
            """,
                unsafe_allow_html=True,
            )
            make_copy_button(slogan, height=32)

    with col2:
        st.markdown("### 🏷️ 产品标签")
        for tag in result["tags"]:
            st.markdown(
                f"""
            <div style="
                display: inline-block;
                background: #E8F5E9;
                color: #2E7D32;
                padding: 6px 16px;
                margin: 4px;
                border-radius: 20px;
                font-size: 14px;
                font-weight: 500;
            ">
                # {tag}
            </div>
            """,
                unsafe_allow_html=True,
            )
            make_copy_button(f"#{tag}", height=30)
            st.markdown("<br>", unsafe_allow_html=True)


# ============================================================
# 初始化 Session State（页面刷新后保持数据）
# ============================================================

# 启动时初始化数据库
init_db()

if "history" not in st.session_state:
    st.session_state.history = load_history()

if "current_result" not in st.session_state:
    st.session_state.current_result = None

if "current_description" not in st.session_state:
    st.session_state.current_description = ""

# ============================================================
# 主界面
# ============================================================

# ---- 标题 ----
st.title("🌱 有机农产品 AI 卖点生成器")
st.markdown(
    "输入您的农产品描述，AI 将自动分析产品特点，"
    "生成 **3 条营销卖点** 和 **5 个热门标签**，助您快速打造产品文案。"
)

st.markdown("---")

# ---- API Key 检查 ----
api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    st.warning("⚠️ 尚未配置 API Key，请按以下步骤操作：")
    st.markdown(
        """
    1. 🌐 访问 [DeepSeek 开放平台](https://platform.deepseek.com) 注册账号
    2. 🔑 进入 **API Keys** 页面，点击 **创建 API Key**
    3. 📋 复制生成的 Key（格式类似 `sk-xxx...`）
    4. 📁 在项目文件夹中创建 `.env` 文件，写入以下内容：
       ```
       DEEPSEEK_API_KEY=你的Key粘贴在这里
       ```
    5. 🔄 重启本应用
    """
    )
    st.markdown("> 💡 可参考项目中的 `.env.example` 文件")

# ---- 输入区域 ----
st.subheader("📝 产品描述")
description = st.text_area(
    "请输入您的有机农产品描述",
    placeholder=(
        "例如：有机种植的新鲜草莓，无农药无激素，"
        "口感香甜多汁，果肉饱满，产地云南高山地区，"
        "当天采摘当天发货，保证新鲜度..."
    ),
    height=140,
    label_visibility="collapsed",
)

# ---- 生成按钮 ----
col_left, col_center, col_right = st.columns([1, 1.2, 1])
with col_center:
    clicked = st.button("🚀 生成卖点", type="primary", use_container_width=True)

if clicked:
    if not description.strip():
        st.warning("⚠️ 请先输入产品描述再生成")
    elif not api_key:
        st.error("❌ 请先按上方说明配置 API Key")
    else:
        with st.spinner("🤖 AI 正在分析您的产品，创作卖点中..."):
            try:
                result = call_deepseek(description.strip())
                st.session_state.current_result = result
                st.session_state.current_description = description.strip()
                add_to_history(description.strip(), result)
                st.rerun()  # 刷新页面以显示结果
            except Exception as e:
                error_msg = str(e)
                if "401" in error_msg or "Unauthorized" in error_msg or "Invalid API Key" in error_msg:
                    st.error(
                        "❌ API Key 无效，请检查 `.env` 文件中的 Key 是否正确。\n\n"
                        "Key 格式应为：`sk-...`"
                    )
                elif "429" in error_msg or "Rate limit" in error_msg:
                    st.error("❌ API 请求频率超限，请稍等片刻后再试。")
                    st.info("💡 新注册账号通常有每分钟请求次数限制。")
                elif "500" in error_msg or "503" in error_msg or "Service" in error_msg:
                    st.error(f"❌ API 服务异常，请稍后重试。")
                else:
                    st.error(f"❌ 生成失败：{e}")
                    st.info("💡 建议：请检查网络连接后，点击按钮重试。")

# ---- 显示结果 ----
if st.session_state.current_result:
    display_result(st.session_state.current_result)

    # 操作按钮行
    st.markdown("<br>", unsafe_allow_html=True)
    btn_col1, btn_col2, btn_col3 = st.columns([1.2, 1.2, 2.6])
    with btn_col1:
        copy_all_button(st.session_state.current_result)
    with btn_col2:
        export_download_button(
            st.session_state.current_result,
            st.session_state.current_description,
        )

# ============================================================
# 侧边栏 —— 历史记录
# ============================================================

with st.sidebar:
    st.header("📚 历史记录")

    if not st.session_state.history:
        st.info("还没有生成记录\n\n输入产品描述并点击生成，历史记录会出现在这里。")
    else:
        st.caption(f"共保存了 {len(st.session_state.history)} 条记录")

        if st.button("🗑️ 清空全部记录", use_container_width=True):
            clear_history()
            st.rerun()

        st.markdown("---")

        # 逐条展示历史
        for i, record in enumerate(st.session_state.history):
            desc = record["description"]
            desc_short = desc[:35] + "..." if len(desc) > 35 else desc

            with st.expander(f"📌 {desc_short}（{record['timestamp']}）"):
                # --- 显示结果 ---
                st.markdown(f"**产品描述：** {desc}")
                st.markdown("**卖点：**")
                for s in record["result"]["slogans"]:
                    st.markdown(f"- {s}")
                st.markdown("**标签：**")
                tags_display = " ".join([f"`#{t}`" for t in record["result"]["tags"]])
                st.markdown(tags_display)

                # --- 操作按钮行 ---
                op_col1, op_col2, op_col3, op_col4 = st.columns([1, 1, 1, 1.5])

                with op_col1:
                    # 重用：把描述加载到输入框
                    if st.button("🔄 重用", key=f"reuse_{record.get('id', i)}"):
                        st.session_state.current_description = desc
                        st.session_state.current_result = record["result"]
                        st.rerun()

                with op_col2:
                    # 编辑描述
                    if st.button("✏️ 编辑", key=f"edit_{record.get('id', i)}"):
                        st.session_state[f"editing_{record.get('id', i)}"] = True
                        st.rerun()

                with op_col3:
                    # 删除单条
                    if st.button("🗑️ 删除", key=f"del_{record.get('id', i)}"):
                        delete_record(record.get("id"))
                        st.toast("已删除该条记录", icon="🗑️")
                        st.rerun()

                # --- 编辑模式：显示输入框 ---
                edit_key = f"editing_{record.get('id', i)}"
                if st.session_state.get(edit_key, False):
                    new_desc = st.text_area(
                        "修改描述",
                        value=desc,
                        key=f"edit_area_{record.get('id', i)}",
                        height=80,
                    )
                    save_col, cancel_col = st.columns(2)
                    with save_col:
                        if st.button("💾 保存", key=f"save_{record.get('id', i)}"):
                            if new_desc.strip():
                                update_description(record.get("id"), new_desc.strip())
                                st.session_state[edit_key] = False
                                st.toast("描述已更新", icon="✅")
                                st.rerun()
                    with cancel_col:
                        if st.button("取消", key=f"cancel_{record.get('id', i)}"):
                            st.session_state[edit_key] = False
                            st.rerun()

    # 底部信息
    st.markdown("---")
    st.caption(f"🤖 模型：{MODEL}")
    st.caption("💚 用爱发电 · 为有机农业助力")
