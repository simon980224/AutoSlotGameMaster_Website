PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS roles (
    code       TEXT    PRIMARY KEY,
    name       TEXT    NOT NULL,
    level      INTEGER NOT NULL UNIQUE,
    sort_order INTEGER NOT NULL
);

-- level 數字越小階級越高；上下層關係以 level 相差 1 判斷
INSERT OR IGNORE INTO roles (code, name, level, sort_order) VALUES
    ('SUPER_ADMIN', '超級管理員', 1, 1),
    ('ADMIN',       '管理員',     2, 2),
    ('USER',        '會員',       3, 3);

CREATE TABLE IF NOT EXISTS users (
    id            TEXT    PRIMARY KEY,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    name          TEXT    NOT NULL,
    role          TEXT    NOT NULL REFERENCES roles(code),
    status        INTEGER NOT NULL DEFAULT 1,
    manager_id    TEXT    NULL REFERENCES users(id),
    created_at    TEXT    NOT NULL,
    updated_at    TEXT    NOT NULL,
    created_by    TEXT    NULL REFERENCES users(id), -- 稽核用，建立者；前端不顯示
    updated_by    TEXT    NULL REFERENCES users(id)   -- 稽核用，最後修改者；前端不顯示
);

CREATE INDEX IF NOT EXISTS idx_users_manager_id ON users(manager_id);
CREATE INDEX IF NOT EXISTS idx_users_role       ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_status     ON users(status);

-- is_active = 0 只是隱藏，不刪除歷史公告；首頁只顯示啟用中的公告
CREATE TABLE IF NOT EXISTS announcements (
    id         TEXT    PRIMARY KEY,
    title      TEXT    NULL,
    content    TEXT    NOT NULL,
    is_active  INTEGER NOT NULL DEFAULT 1,
    created_at TEXT    NOT NULL,
    updated_at TEXT    NOT NULL,
    created_by TEXT    NULL REFERENCES users(id),
    updated_by TEXT    NULL REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_announcements_is_active ON announcements(is_active);

-- 每個帳號一列，記錄「今日不再顯示」是哪一天按的；換日後該列自然過期，不用另外清理
CREATE TABLE IF NOT EXISTS announcement_dismissals (
    user_id      TEXT PRIMARY KEY REFERENCES users(id),
    dismissed_on TEXT NOT NULL,
    updated_at   TEXT NOT NULL
);
