# 自動老虎機管理網站

**AutoSlotGameMaster_Website** — Flask + SQLite + Bootstrap 5 的會員／管理員管理系統（無 JS 框架）。

完整規格見 [docs/技術文件\_v3.0.md](docs/技術文件_v3.0.md)。

## 環境需求

- Python 3.9+
- 無需外部服務；Bootstrap 與 Font Awesome 已放在 `app/static/vendor/`，可完全離線運行

## 安裝與啟動

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env     # 編輯 .env
python scripts\init_db.py       # 建表並建立初始 SUPER_ADMIN
python run.py                   # http://127.0.0.1:5000
```

`init_db.py` 會建立一個超級管理員（預設帳號 `superadmin`）。若 `.env` 的
`INIT_SUPER_ADMIN_PASSWORD` 留空，會自動產生一組亂數密碼並在終端機印出**一次**，
請立即登入並從「個人資料 → 修改密碼」更換。

系統初始只有這一個帳號，管理員與會員一律從介面建立。

## 正式環境部署

1. `.env` 設定：

   ```dotenv
   APP_ENV=production
   SECRET_KEY=<python -c "import secrets; print(secrets.token_hex(32))">
   SESSION_COOKIE_SECURE=1
   ```

   `APP_ENV=production` 時，若 `SECRET_KEY` 仍是預設值或未啟用 `SESSION_COOKIE_SECURE`，
   應用程式會直接拒絕啟動。

2. 以 WSGI server 啟動，不要用 `run.py` 的開發伺服器：

   ```powershell
   pip install waitress
   waitress-serve --host=127.0.0.1 --port=8000 run:app
   ```

3. 前面架反向代理（IIS / nginx）處理 HTTPS，並定期備份 `instance/app.db`。

## 測試

```powershell
pytest
```

## 目錄說明

| 路徑                         | 用途                                                          |
| ---------------------------- | ------------------------------------------------------------- |
| `app/routes/`                | 頁面路由與 `/api/*` 端點（僅 GET / POST）                     |
| `app/services/`              | 商業邏輯與資料存取                                            |
| `app/auth/`                  | 登入裝飾器與 Role + Scope 權限判斷                            |
| `app/errors/`                | `ApiError` 與統一回應格式                                     |
| `app/validation.py`          | Request 欄位解析與驗證                                        |
| `app/templates/users/`       | 母頁籤「用戶管理」，底下分 `admins/`、`members/`、`partials/` |
| `app/static/js/list-view.js` | 列表頁共用的查詢／分頁／表格元件                              |
| `scripts/init_db.py`         | 資料庫初始化與初始管理員                                      |

## 約定

- 新增與編輯表單一律用 Bootstrap Modal（置中彈出視窗）在原頁面開啟，不另開新頁。
- 列表頁一律透過 `ListView.create()` 建立，查詢、狀態篩選與分頁不重複實作。
- API 只使用 GET / POST；HTTP status 只使用 200 / 400 / 401 / 403 / 500。
- `id`、`manager_id` 為 UUID4 字串；`role` 回傳 `{code, name}`；`status` 為 boolean。
- 角色的中文名稱與階級集中在 `roles` 表，程式與前端都不寫死。
- 所有權限一律由後端檢查，前端隱藏選單只是 UI 體驗。
