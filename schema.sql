-- ============================================================
-- 🌱 有机农产品 AI 卖点生成器 — 数据库建表脚本
-- 引擎：SQLite 3
-- ============================================================

-- 历史记录表
CREATE TABLE IF NOT EXISTS history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp   TEXT    NOT NULL,   -- 生成时间  "YYYY-MM-DD HH:MM:SS"
    description TEXT    NOT NULL,   -- 用户输入的产品描述
    slogans     TEXT    NOT NULL,   -- 卖点 JSON 数组  ["卖点1","卖点2","卖点3"]
    tags        TEXT    NOT NULL    -- 标签 JSON 数组  ["标签1","标签2",...]
);
