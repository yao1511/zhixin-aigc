from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.api import detection, admin

app = FastAPI(title="智心AIGC检测系统", version="1.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("reports", exist_ok=True)

# 静态文件服务
app.mount("/reports", StaticFiles(directory="reports"), name="reports")

# 注册路由
app.include_router(detection.router, prefix="/api", tags=["检测"])
app.include_router(admin.router, prefix="/api", tags=["后台管理"])

@app.get("/")
async def root():
    return {"message": "智心AIGC检测系统API", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
