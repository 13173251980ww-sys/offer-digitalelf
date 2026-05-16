from fastapi import FastAPI

app = FastAPI(title="Backend API")

@app.get("/")
def index():
    return {"message": "hello"}
