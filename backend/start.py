#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""启动后端服务器"""

import uvicorn
from app.main import app

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=9132,
        reload=True
    )