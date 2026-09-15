"""跨模組共用常數；值必須與 docs/技術文件_v3.0.md 一致。"""

# 角色 code，與 roles 表的主鍵相同；中文名稱與階級一律查 roles 表，不寫死在這裡
ROLE_SUPER_ADMIN = "SUPER_ADMIN"
ROLE_ADMIN = "ADMIN"
ROLE_USER = "USER"

ALL_ROLES = (ROLE_SUPER_ADMIN, ROLE_ADMIN, ROLE_USER)

# 錯誤碼：前端依 code 決定 UI 行為，不可依賴 message 字串
ERROR_BAD_REQUEST = "BAD_REQUEST"
ERROR_UNAUTHORIZED = "UNAUTHORIZED"
ERROR_FORBIDDEN = "FORBIDDEN"
ERROR_INTERNAL = "INTERNAL_ERROR"

# session 中只存 user id，其餘欄位每次請求重查，避免資料過期
SESSION_USER_ID_KEY = "user_id"

# 欄位長度與密碼強度限制（API 邊界驗證用）
MAX_USERNAME_LENGTH = 100
MAX_NAME_LENGTH = 100
MIN_PASSWORD_LENGTH = 8
