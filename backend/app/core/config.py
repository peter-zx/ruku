# -*- coding: utf-8 -*-
import os
from pathlib import Path


class Settings:
    """应用配置"""
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    print(f"DEBUG: BASE_DIR: {BASE_DIR}")
    EXCEL_PATH = str(BASE_DIR / "产品清单.xlsx")
    UPLOADS_DIR = BASE_DIR / "uploads"
    print(f"DEBUG: UPLOADS_DIR: {UPLOADS_DIR}")
    HOST = "127.0.0.1"
    PORT = 9132

    def __init__(self):
        self.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        # 延迟导入避免循环依赖
        from .excel_manager import ExcelManager
        from .image_processor import ImageProcessor
        self.excel_manager = ExcelManager(self.EXCEL_PATH, str(self.UPLOADS_DIR))
        self.image_processor = ImageProcessor(str(self.UPLOADS_DIR))


settings = Settings()
