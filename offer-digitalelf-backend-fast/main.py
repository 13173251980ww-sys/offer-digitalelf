"""
Offer Digital Elf - AI面试系统 入口文件

使用 uvicorn (BSD License) 启动 FastAPI (MIT License) 服务

启动方式：
    python main.py
    或通过 PyInstaller 打包后的可执行文件直接运行

环境变量配置项：
    FASTAPI_PORT - 服务监听端口，默认 5000
"""
import os
import uvicorn  # ASGI 服务器 (BSD License)
from src.app import app

if __name__ == "__main__":
    port = int(os.environ.get("FASTAPI_PORT", 5000))
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")
