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
    created_by    TEXT    NULL REFERENCES users(id),
    updated_by    TEXT    NULL REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_users_manager_id ON users(manager_id);
CREATE INDEX IF NOT EXISTS idx_users_role       ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_status     ON users(status);
