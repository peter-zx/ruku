# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

BASE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_DIR))
from app.core.config import settings
from app.api.routes import router

DIST_PATH = BASE_DIR.parent.parent / "frontend" / "dist"


def create_app() -> FastAPI:
    _app = FastAPI(title="产品清单管理系统", version="1.0.0")

    _app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API 路由
    _app.include_router(router)

    # 上传文件静态服务
    uploads_path = str(settings.UPLOADS_DIR)
    if os.path.exists(uploads_path):
        _app.mount("/uploads", StaticFiles(directory=uploads_path, html=False), name="uploads")

    # 前端静态文件（生产模式）
    if DIST_PATH.exists():
        assets_path = DIST_PATH / "assets"
        if assets_path.exists():
            _app.mount("/assets", StaticFiles(directory=str(assets_path), html=False), name="assets")

        @_app.get("/")
        async def serve_index():
            return FileResponse(str(DIST_PATH / "index.html"))

    return _app


app = create_app()


# SPA fallback 中间件：确保 /api/* 永远不会被 SPA 处理
@app.middleware("http")
async def spa_fallback(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/") or path.startswith("/uploads"):
        return await call_next(request)
    response = await call_next(request)
    if response.status_code == 404 and not path.startswith("/api"):
        if DIST_PATH.exists():
            return FileResponse(str(DIST_PATH / "index.html"))
    return response
