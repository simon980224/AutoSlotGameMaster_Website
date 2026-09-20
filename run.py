"""啟動入口。

正式環境請以 WSGI server 載入 `app`（例如 waitress-serve --port=8000 run:app）。
"""

import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    debug = app.config["APP_ENV"].lower() == "development"
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5001")),
        debug=debug,
    )
