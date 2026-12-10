"""启动 Web 服务：python run.py → http://127.0.0.1:8000"""

import os

import uvicorn

if __name__ == "__main__":
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "8000"))
    uvicorn.run("web.app:app", host=host, port=port)
