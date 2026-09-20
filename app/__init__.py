"""Application factory。

組裝順序固定：載入設定 → 檢查正式環境 → 掛上擴充套件 → 註冊 blueprint → 註冊錯誤處理。
測試會傳入 TestConfig 建立獨立的 app 實例，因此不要在模組層級建立全域 app。
"""

from flask import Flask
from flask_wtf.csrf import CSRFProtect

from app import db
from app.config import Config, check_production_config
from app.errors.handlers import register_error_handlers
from app.routes import admins, announcements, auth, dashboard, me, pages, users

csrf = CSRFProtect()


def create_app(config_object=Config) -> Flask:
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_object)

    # 中文訊息直接輸出，不要被轉成 \uXXXX
    app.json.ensure_ascii = False

    # 設定不安全時寧可啟動失敗，也不要帶著預設 SECRET_KEY 上線
    check_production_config(app.config)

    # 所有會改變資料的請求都需要 CSRF token（見 static/js/api.js）
    csrf.init_app(app)
    # 只註冊 teardown，連線本身是 lazy 建立
    db.init_app(app)

    app.register_blueprint(pages.bp)   # 頁面
    app.register_blueprint(auth.bp)    # /api/auth/*
    app.register_blueprint(users.bp)   # /api/users/*
    app.register_blueprint(admins.bp)  # /api/admins/*
    app.register_blueprint(me.bp)      # /api/me/*
    app.register_blueprint(dashboard.bp)  # /api/dashboard/*
    app.register_blueprint(announcements.bp)  # /api/announcements/*

    # 放在最後，確保能接到 blueprint 內拋出的 ApiError
    register_error_handlers(app)
    return app
