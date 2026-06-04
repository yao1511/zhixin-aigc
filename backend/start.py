#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智心AIGC检测系统 - 后端启动脚本
"""

import uvicorn
import os
import sys

# 确保工作目录正确
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("reports", exist_ok=True)

if __name__ == "__main__":
    print("=" * 50)
    print("智心AIGC检测系统 - 后端服务")
    print("=" * 50)
    print("服务地址: http://localhost:8000")
    print("API文档: http://localhost:8000/docs")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
