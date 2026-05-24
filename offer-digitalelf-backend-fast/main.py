import os
import uvicorn
from src.app import app

if __name__ == "__main__":
    port = int(os.environ.get("FASTAPI_PORT", 5000))
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")
