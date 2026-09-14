# Xx管理網站 技術文件（簡化版）

版本：v2.0（簡化）｜日期：2026-09-14｜前身：v1.0 完整技術文件

---

## 1. 文件目的

定義「Xx管理網站」第一階段 Web 管理系統的 MVP 技術規格，供 2 人開發團隊作為 FE/BE、API、資料庫、權限的共同依據。

本階段不含 EXE 控制功能。

---

## 2. 專案總覽

| 項目 | 規格 |
| --- | --- |
| 專案名稱 | Xx管理網站 |
| 目前範圍 | Web 管理網站／會員管理 |
| 未納入 | EXE 控制、第三方服務、付款、AI |
| 使用者層級 | SUPER_ADMIN → ADMIN → USER |
| Frontend | **不使用框架**：原生 HTML + CSS + JavaScript（由 Flask Jinja2 提供頁面） |
| Backend | Python Flask |
| Database | SQLite |
| 部署 | On-Premises / Local Server（Flask 同時提供前端靜態檔） |
| 團隊 | 2 位開發者 |
| MVP 時程 | 1 週 |
| 認證 | Flask Session / Cookie |
| API 格式 | JSON REST API（僅 GET / POST） |

---

## 3. 角色與權限模型

Role 決定功能能力，Scope 決定可管理的資料範圍。Admin 與 User 共用同一張 `users` 表，以 `role` 區分。

| 角色 | 可管理範圍 | 主要能力 |
| --- | --- | --- |
| SUPER_ADMIN | 全部 | 管理 ADMIN、USER；指派 User 給 Admin |
| ADMIN | 自己所屬 USER | 查看、建立、修改、啟用／停用所屬 User |
| USER | 自己 | 查看／修改自己的個人資料 |

關鍵關係：`User.manager_id` → `Admin.id`。ADMIN 僅能操作 `manager_id` 等於自己的 User。

---

## 4. 功能範圍

### 4.1 Frontend

| ID | 項目 | 說明 | 優先 |
| --- | --- | --- | --- |
| FE-01 | 登入頁 | 帳號、密碼輸入及登入 | P0 |
| FE-02 | 登出 | 登出系統 | P0 |
| FE-03 | 共用網站框架 | Header、選單、內容區 | P0 |
| FE-04 | 首頁 | 登入後首頁 | P1 |
| FE-05 | 個人資料頁 | 查看自己的會員資料 | P0 |
| FE-06 | 修改個人資料 | 修改姓名 | P0 |
| FE-07 | 修改密碼 | 修改登入密碼 | P1 |
| FE-08 | 用戶列表 | 顯示用戶清單 | P0 |
| FE-09 | 建立用戶 | 建立用戶表單 | P0 |
| FE-10 | 用戶詳細資料 | 顯示用戶完整資訊 | P0 |
| FE-11 | 編輯用戶 | 修改用戶資料 | P0 |
| FE-12 | 啟用／停用用戶 | 管理用戶狀態 | P0 |
| FE-13 | 用戶搜尋 | 搜尋用戶 | P1 |
| FE-14 | 管理員列表 | 顯示管理員清單 | P0 |
| FE-15 | 建立管理員 | 建立管理員表單 | P0 |
| FE-16 | 管理員詳細資料 | 顯示管理員資訊 | P0 |
| FE-17 | 編輯管理員 | 修改管理員資料 | P0 |
| FE-18 | 啟用／停用管理員 | 管理管理員狀態 | P0 |
| FE-19 | 用戶指派 | 將用戶指派給管理員 | P0 |
| FE-20 | 所屬用戶列表 | 管理員查看自己管理的用戶 | P0 |
| FE-21 | 角色介面控制 | 依角色顯示不同功能 | P0 |
| FE-22 | 操作確認視窗 | 停用、刪除等操作確認 | P1 |
| FE-23 | 成功／錯誤提示 | 顯示操作結果 | P1 |
| FE-24 | Loading 狀態 | API 操作中的等待畫面 | P1 |
| FE-25 | 權限不足頁面 | 無權限時顯示提示 | P1 |

### 4.2 Backend

| ID | 項目 | 說明 | 優先 |
| --- | --- | --- | --- |
| BE-01 | 登入功能 | 驗證帳號密碼 | P0 |
| BE-02 | 登出功能 | 清除登入狀態 | P0 |
| BE-03 | 登入狀態確認 | 確認目前使用者登入狀態 | P0 |
| BE-04 | 個人資料查詢 | 取得目前使用者資料 | P0 |
| BE-05 | 個人資料修改 | 修改目前使用者資料 | P0 |
| BE-06 | 修改密碼 | 修改目前使用者密碼 | P1 |
| BE-07 | 用戶列表 | 取得用戶清單 | P0 |
| BE-08 | 用戶詳細資料 | 取得指定用戶資料 | P0 |
| BE-09 | 建立用戶 | 建立新的用戶 | P0 |
| BE-10 | 編輯用戶 | 修改用戶資料 | P0 |
| BE-11 | 啟用／停用用戶 | 切換 `status` | P0 |
| BE-12 | 刪除用戶 | 刪除用戶 | P1 |
| BE-13 | 用戶搜尋 | 提供用戶搜尋 | P1 |
| BE-14 | 管理員列表 | 取得管理員清單 | P0 |
| BE-15 | 管理員詳細資料 | 取得管理員資料 | P0 |
| BE-16 | 建立管理員 | 建立管理員帳號 | P0 |
| BE-17 | 編輯管理員 | 修改管理員資料 | P0 |
| BE-18 | 啟用／停用管理員 | 切換 `status` | P0 |
| BE-19 | 刪除管理員 | 刪除管理員 | P1 |
| BE-20 | 用戶指派管理員 | 建立管理員與用戶關係 | P0 |
| BE-21 | 管理員所屬用戶 | 查詢管理員所管理的用戶 | P0 |
| BE-22 | 管理範圍限制 | 管理員只能操作所屬用戶 | P0 |
| BE-23 | 角色權限控制 | SUPER_ADMIN／ADMIN／USER 各自邊界 | P0 |
| BE-24 | 帳號狀態驗證 | `status = false` 不可登入 | P0 |
| BE-25 | 資料驗證 | 驗證新增／修改資料 | P0 |
| BE-26 | 錯誤處理 | 統一處理操作錯誤 | P1 |

---

## 5. 資料模型（FE / BE 共用契約）

### 5.1 User

| 欄位 | 型別 | 必填 | 規則 |
| --- | --- | --- | --- |
| id | str | 是 | 唯一 ID，字串。**宣告規範待定**（見 §14） |
| username | str | 是 | 唯一登入帳號 |
| name | str | 是 | 顯示名稱 |
| role | str | 是 | `"SUPER_ADMIN"` / `"ADMIN"` / `"USER"` |
| status | bool | 是 | `true` = 啟用，`false` = 停用 |
| manager_id | str / null | 否 | USER 的管理員 ID（str，同 id 規範）；ADMIN / SUPER_ADMIN 為 null |
| created_at | datetime | 是 | 建立時間（ISO 8601） |
| updated_at | datetime | 是 | 更新時間（ISO 8601） |
| password | str | 否 | **禁止回傳**；DB 僅保存 hash |

> 已移除 `email` 欄位。前端永遠不可依賴 `password` 欄位；密碼只出現在建立／修改密碼的 Request。

### 5.2 Request / Response Models

| Model | 格式 |
| --- | --- |
| LoginRequest | `{ "username": "admin01", "password": "********" }` |
| LoginResponse | `{ "user": { "id": "1", "username": "admin01", "name": "管理員", "role": "ADMIN", "status": true, "manager_id": null } }` |
| CreateUserRequest | `{ "username": "user001", "name": "使用者 001", "password": "********", "manager_id": "10" }` |
| UpdateUserRequest | `{ "id": "101", "name": "新的名稱" }` |
| CreateAdminRequest | `{ "username": "admin02", "name": "管理員 02", "password": "********" }` |
| UpdateAdminRequest | `{ "id": "20", "name": "新的管理員名稱" }` |
| StatusRequest | `{ "id": "101", "status": false }` |
| DeleteRequest | `{ "id": "101" }` |
| AssignManagerRequest | `{ "id": "101", "manager_id": "20" }` |
| ProfileUpdateRequest | `{ "name": "新的名稱" }` |
| ChangePasswordRequest | `{ "old_password": "********", "new_password": "********" }` |
| UserListResponse | `{ "items": [], "total": 0, "page": 1, "page_size": 20 }` |
| SuccessResponse | `{ "success": true, "data": null }` |
| ErrorResponse | `{ "success": false, "error": { "code": "NOT_FOUND", "message": "找不到指定的用戶" } }` |

### 5.3 關於 `AssignUserRequest`（你的提問）

**結論：不需要保留這個名字，但「指派」這個 API 仍然需要。**

理由：

1. 原本它只有一個欄位 `{ "manager_id": 20 }`，`id` 靠 URL path 帶入。現在 API 只用 GET / POST、不走 RESTful path 參數，`id` 必須進 body，變成 `{ "id": "101", "manager_id": "20" }` —— 這已經跟一般 Update 的形狀完全一樣，再取一個獨立 Model 名稱只是多一層命名負擔。
2. 但**不建議把 `manager_id` 併進 `UpdateUserRequest`**。指派的權限是 SUPER_ADMIN 專屬，而修改用戶資料 ADMIN 也能做；合併會讓 ADMIN 有機會偷改 `manager_id`，權限檢查變複雜。
3. 所以：**保留獨立 endpoint `POST /api/users/assign-manager`，Model 命名統一為 `AssignManagerRequest`**（見上表），不再用 `AssignUserRequest` 這個名稱。

---

## 6. API 規格

僅使用 **GET**（查詢）與 **POST**（新增／修改／刪除等所有寫入）兩種方法。查詢參數走 query string，寫入參數走 JSON body。

| Method | Endpoint | Request | Response | 角色 |
| --- | --- | --- | --- | --- |
| POST | /api/auth/login | LoginRequest | LoginResponse | 公開 |
| POST | /api/auth/logout | — | SuccessResponse | 登入者 |
| GET | /api/auth/me | — | User | 登入者 |
| GET | /api/users | query: `page`, `page_size`, `search` | UserListResponse | SUPER_ADMIN / ADMIN |
| GET | /api/users/detail | query: `id` | User | SUPER_ADMIN / ADMIN / 本人 |
| POST | /api/users/create | CreateUserRequest | User | SUPER_ADMIN / ADMIN |
| POST | /api/users/update | UpdateUserRequest | User | SUPER_ADMIN / 管理範圍 / 本人 |
| POST | /api/users/status | StatusRequest | User | SUPER_ADMIN / 管理範圍 |
| POST | /api/users/delete | DeleteRequest | SuccessResponse | SUPER_ADMIN |
| POST | /api/users/assign-manager | AssignManagerRequest | SuccessResponse | SUPER_ADMIN |
| GET | /api/admins | query: `page`, `page_size`, `search` | UserListResponse | SUPER_ADMIN |
| GET | /api/admins/detail | query: `id` | User | SUPER_ADMIN |
| POST | /api/admins/create | CreateAdminRequest | User | SUPER_ADMIN |
| POST | /api/admins/update | UpdateAdminRequest | User | SUPER_ADMIN |
| POST | /api/admins/status | StatusRequest | User | SUPER_ADMIN |
| POST | /api/admins/delete | DeleteRequest | SuccessResponse | SUPER_ADMIN |
| GET | /api/admins/users | query: `id` | UserListResponse | SUPER_ADMIN / 該 ADMIN |
| POST | /api/me/update | ProfileUpdateRequest | User | 登入者 |
| POST | /api/me/password | ChangePasswordRequest | SuccessResponse | 登入者 |

實作原則：

- 所有 `/api/*` 回應為 JSON，統一包裝：成功 `{"success": true, "data": ...}`、失敗 `{"success": false, "error": {...}}`。
- 寫入一律 POST，即使語意是刪除或修改狀態。

---

## 7. HTTP Status / Error Code

只用 4 個 status code。

| HTTP | 情境 | Code |
| --- | --- | --- |
| 200 | 成功（查詢／建立／修改／刪除皆用 200） | — |
| 400 | Request 格式錯誤、欄位驗證失敗、資源不存在、帳號重複 | `BAD_REQUEST` |
| 401 | 未登入、認證失敗、帳號已停用 | `UNAUTHORIZED` |
| 403 | 已登入但無權限 | `FORBIDDEN` |
| 500 | 未預期伺服器錯誤 | `INTERNAL_ERROR` |

規則：

- 錯誤 response 不回傳 stack trace、SQL、password 或內部敏感資訊。
- 前端依 `code` 決定 UI 行為，不依賴 `message` 字串做邏輯判斷；`message` 只用於顯示。

---

## 8. SQLite 資料庫設計

### 8.1 users

| 欄位 | 型別 | Constraint |
| --- | --- | --- |
| id | TEXT | PK |
| username | TEXT | NOT NULL, UNIQUE |
| password_hash | TEXT | NOT NULL |
| name | TEXT | NOT NULL |
| role | TEXT | NOT NULL |
| status | INTEGER | NOT NULL DEFAULT 1（1 = 啟用，0 = 停用） |
| manager_id | TEXT | NULL, FK → users.id |
| created_at | TEXT | NOT NULL（ISO 8601） |
| updated_at | TEXT | NOT NULL（ISO 8601） |

```sql
CREATE TABLE users (
    id            TEXT    PRIMARY KEY,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    name          TEXT    NOT NULL,
    role          TEXT    NOT NULL,
    status        INTEGER NOT NULL DEFAULT 1,
    manager_id    TEXT    NULL REFERENCES users(id),
    created_at    TEXT    NOT NULL,
    updated_at    TEXT    NOT NULL
);

CREATE INDEX idx_users_manager_id ON users(manager_id);
CREATE INDEX idx_users_role       ON users(role);
CREATE INDEX idx_users_status     ON users(status);
```

說明：

- `id` 改為 TEXT，由後端產生，不使用 AUTOINCREMENT。ID 產生規則待定（見 §14）。
- 已移除 `email` 欄位。
- SQLite 沒有 BOOLEAN，`status` 以 INTEGER 0/1 儲存，Backend 在 API 邊界轉成 JSON 的 `true` / `false`。
- SQLite 需啟用 `PRAGMA foreign_keys = ON`。
- `manager_id` 必須指向 `role = 'ADMIN'` 的使用者，由後端在建立／指派時驗證。

---

## 9. 建議 Flask 專案結構

```
app/
├─ __init__.py
├─ config.py
├─ models/
│  └─ user.py
├─ routes/
│  ├─ auth.py
│  ├─ users.py
│  ├─ admins.py
│  └─ me.py
├─ services/
│  ├─ auth_service.py
│  └─ user_service.py
├─ auth/
│  └─ decorators.py
├─ errors/
│  └─ handlers.py
├─ static/
│  ├─ css/
│  └─ js/
├─ templates/
└─ tests/
instance/
└─ app.sqlite3
```

---

## 10. 認證與安全規格

- 密碼使用 `werkzeug.security` 的 `generate_password_hash` / `check_password_hash`，禁止明文儲存。
- 登入成功後使用 Flask session（HttpOnly cookie）；不把 password 或 secret 傳給前端。
- Cookie 設定 `HttpOnly`、`SameSite=Lax`；HTTPS 環境啟用 `Secure`。
- 使用 session/cookie 認證時，寫入類請求需 CSRF 防護。
- **所有權限必須由 Backend 強制檢查**；前端隱藏選單只是 UI 體驗，不是安全機制。
- `username` 唯一；字串長度與必填欄位驗證固定化。
- `status = false` 不可登入；已登入帳號每次需權限的請求仍應重新檢查狀態。
- 使用 parameterized query，不拼接 SQL。
- 登入錯誤訊息不透露帳號是否存在。
- 正式環境需設定 `SECRET_KEY`、DB 路徑、`debug = False`。

---

## 11. 權限矩陣

| 操作 | SUPER_ADMIN | ADMIN | USER |
| --- | --- | --- | --- |
| 登入 | ✓ | ✓ | ✓ |
| 查看／修改自己的資料 | ✓ | ✓ | ✓ |
| 查看 User 列表 | ✓ | ✓（所屬） | — |
| 建立 User | ✓ | ✓ | — |
| 修改 User | ✓ | ✓（所屬） | — |
| 啟用／停用 User | ✓ | ✓（所屬） | — |
| 刪除 User | ✓ | — | — |
| 查看／建立／修改 Admin | ✓ | — | — |
| 啟用／停用／刪除 Admin | ✓ | — | — |
| 指派 User → Admin | ✓ | — | — |

---

## 12. 前端頁面與路由

| 頁面 | 路由 | 可見角色 |
| --- | --- | --- |
| 登入 | /login | 全部（未登入） |
| 首頁 | / | 登入者 |
| 個人資料 | /profile | 登入者 |
| User 列表 | /users | SUPER_ADMIN / ADMIN |
| 新增 User | /users/new | SUPER_ADMIN / ADMIN |
| User 詳情 | /users/detail?id=xxx | SUPER_ADMIN / ADMIN / 本人 |
| Admin 列表 | /admins | SUPER_ADMIN |
| 新增 Admin | /admins/new | SUPER_ADMIN |
| Admin 詳情 | /admins/detail?id=xxx | SUPER_ADMIN |

---

## 13. 前後端協作規則

- FE 與 BE 以 API Model 為唯一資料契約；欄位名稱一律 **snake_case**。
- `role` 固定為 `"SUPER_ADMIN"` / `"ADMIN"` / `"USER"` 三個字串值。
- `status` 為 boolean：`true` = 啟用，`false` = 停用。JSON 不得傳 `"ACTIVE"` / `0` / `"1"` 等其他形式。
- `id` 與 `manager_id` 一律為 **字串**；前端不得自行產生正式資源 ID，也不得對 ID 做數值運算或排序。
- 日期固定 ISO 8601，例如 `2026-09-14T13:42:00+08:00`。
- Request 不可把整個 User Model 原封不動送回更新 API；依 UpdateRequest 定義的可修改欄位送出。
- Backend 新增欄位時先更新本文件，再進行 UI 串接。
- Frontend 不自行推導管理範圍；列表資料以 Backend 回傳為準。

---

## 14. 未決策事項

1. **`id` 字串的宣告規範**（格式、長度、產生方式，例如 UUID4 / 短碼 / 有前綴的序號）——開發前需定案。
2. Session cookie 與 CSRF 的具體實作方式。
3. 刪除功能是否真的需要（管理系統通常優先使用停用）。
4. pagination 是否第一版就上線（API 已預留）。
5. 是否需要 Audit Log（建議第二階段）。
6. 正式環境 HTTPS、反向代理、備份策略。

> 已定案並自本版起生效：Frontend 不使用框架；`id` / `manager_id` 型別為 str；移除 `email`；`role` 為 str；`status` 為 bool；API 僅 GET / POST。

---

## 15. MVP 一週開發切分

| 階段 | FE | BE |
| --- | --- | --- |
| Day 1 | 登入、共用框架、頁面骨架 | Flask 基礎、SQLite、User model、登入 |
| Day 2 | User 列表／詳情 | User 查詢 API、scope |
| Day 3 | 新增／編輯 User | User CRUD、驗證、狀態 |
| Day 4 | Admin 列表／新增／編輯 | Admin CRUD、角色權限 |
| Day 5 | 指派 User、個人資料 | manager 關係、me API、整合 |
| Day 6 | 錯誤／Loading／權限 UI | 錯誤處理、安全設定、測試 |
| Day 7 | 整合測試、修 bug、部署 | 整合測試、DB 初始化、部署驗證 |

P1 功能（刪除、搜尋、修改密碼、首頁進階資訊）可延後；P0 的登入、角色、User/Admin CRUD、manager 關係與權限不可省略。

---

## 16. 測試規格

| 測試類型 | 必測項目 |
| --- | --- |
| Auth | 正確登入、錯誤密碼、停用帳號、登出、未登入呼叫 API |
| Role | SUPER_ADMIN／ADMIN／USER 各權限邊界 |
| Scope | ADMIN 不能查看／修改其他 ADMIN 的 User |
| CRUD | 建立、查詢、修改、停用、刪除 |
| Validation | 空欄位、重複 username、非法 role、`status` 非 boolean |
| Relationship | `manager_id` 必須指向 ADMIN，不可指向 USER |
| Security | password 不出現在 response；未授權 API 回 401 / 403 |
| Integration | 登入 → 列表 → 建立 → 編輯 → 指派 → 個人資料 完整流程 |

---

## 17. 驗收標準

1. 可以登入、登出，且 `status = false` 的帳號無法登入。
2. SUPER_ADMIN 可管理所有 ADMIN 與 USER。
3. ADMIN 只能看到並操作自己管理範圍內的 USER。
4. USER 只能查看／修改自己的個人資料。
5. SUPER_ADMIN 可將 USER 指派給指定 ADMIN。
6. FE/BE 對 `role`（str）、`status`（bool）、`id` / `manager_id`（str）的定義一致。
7. 所有 API 皆有成功、驗證失敗、未登入、無權限的處理。
8. 密碼不以明文進 DB，API response 不回傳 password。
9. SQLite DB 可初始化並在 On-Premises 環境正常啟動。

---

## 18. 第二階段預留

EXE 管理／控制、細粒度 Permission、Audit Log、批次建立／停用、CSV 匯入匯出、通知與系統設定。

第二階段沿用本階段 User / Role / manager scope 的資料關係，不重新設計會員權限核心。

---

## 附錄 A：核心 JSON 範例

登入

```http
POST /api/auth/login
```

```json
{ "username": "admin01", "password": "********" }
```

建立 User

```http
POST /api/users/create
```

```json
{
  "username": "user001",
  "name": "使用者 001",
  "password": "********",
  "manager_id": "10"
}
```

停用 User

```http
POST /api/users/status
```

```json
{ "id": "101", "status": false }
```

指派 Admin

```http
POST /api/users/assign-manager
```

```json
{ "id": "101", "manager_id": "20" }
```

成功

```json
{
  "success": true,
  "data": {
    "id": "101",
    "username": "user001",
    "name": "使用者 001",
    "role": "USER",
    "status": true,
    "manager_id": "20",
    "created_at": "2026-09-14T13:42:00+08:00",
    "updated_at": "2026-09-14T13:42:00+08:00"
  }
}
```

錯誤

```json
{
  "success": false,
  "error": { "code": "FORBIDDEN", "message": "沒有權限執行此操作" }
}
```

---

## 附錄 B：最小可交付物

- 可啟動的 Flask Web Backend（同時提供前端頁面與靜態檔）
- SQLite 初始化腳本與初始 SUPER_ADMIN 建立方式
- 完整 Auth / User / Admin / Assignment / Me API（GET / POST）
- 原生 HTML/CSS/JS 的登入、會員管理、管理員管理、指派、個人資料頁
- Role + Scope 權限控制
- API Model / Error Model
- 基本自動化測試
- On-Premises 啟動與設定說明

— 文件結束 —
