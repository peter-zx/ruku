# -*- coding: utf-8 -*-
"""图片处理服务"""

import os
import uuid
from pathlib import Path
from PIL import Image as PILImage
from io import BytesIO


class ImageProcessor:
    """图片处理服务"""

    def __init__(self, uploads_dir):
        self.uploads_dir = Path(uploads_dir)
        self.original_dir = self.uploads_dir / "original"
        self.thumbnail_dir = self.uploads_dir / "thumbnail"
        # 创建目录
        self.original_dir.mkdir(parents=True, exist_ok=True)
        self.thumbnail_dir.mkdir(parents=True, exist_ok=True)

    def process_image(self, file_content, filename):
        """
        处理图片
        
        Args:
            file_content: 文件内容
            filename: 原始文件名
            
        Returns:
            dict: 图片信息
        """
        # 生成唯一文件名
        ext = Path(filename).suffix.lower()
        unique_name = f"{uuid.uuid4().hex}{ext}"
        
        # 保存原图
        original_path = self.original_dir / unique_name
        with open(original_path, "wb") as f:
            f.write(file_content)
        
        # 获取原图信息
        with PILImage.open(original_path) as img:
            original_width, original_height = img.size
            original_size = os.path.getsize(original_path)
        
        # 生成缩略图
        thumbnail_path, thumbnail_info = self._generate_thumbnail(original_path, unique_name)
        
        return {
            "original_filename": filename,
            "stored_filename": unique_name,
            "thumbnail_filename": thumbnail_info["filename"] if thumbnail_info else None,
            "original_size": original_size,
            "thumbnail_size": thumbnail_info["size"] if thumbnail_info else None,
            "width": original_width,
            "height": original_height,
            "thumbnail_width": thumbnail_info["width"] if thumbnail_info else None,
            "thumbnail_height": thumbnail_info["height"] if thumbnail_info else None,
            "original_path": str(original_path),
            "thumbnail_path": str(thumbnail_path) if thumbnail_path else None
        }

    def _generate_thumbnail(self, original_path, unique_name):
        """
        生成缩略图
        
        Args:
            original_path: 原图路径
            unique_name: 唯一文件名
            
        Returns:
            tuple: (缩略图路径, 缩略图信息)
        """
        try:
            with PILImage.open(original_path) as img:
                # 计算缩放比例
                max_size = 800 * 1024  # 800KB
                quality = 85
                
                # 先尝试按比例缩放
                width, height = img.size
                max_dimension = 1920  # 最大边长
                
                if width > max_dimension or height > max_dimension:
                    if width > height:
                        new_width = max_dimension
                        new_height = int(height * (max_dimension / width))
                    else:
                        new_height = max_dimension
                        new_width = int(width * (max_dimension / height))
                    img = img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)
                
                # 保存缩略图并检查大小
                thumbnail_filename = f"thumb_{unique_name}"
                thumbnail_path = self.thumbnail_dir / thumbnail_filename
                
                # 尝试不同的质量以确保大小在800KB以内
                for q in range(quality, 50, -5):
                    buffer = BytesIO()
                    img.save(buffer, format="JPEG" if unique_name.lower().endswith(".jpg") else "PNG", quality=q, optimize=True)
                    buffer.seek(0)
                    content = buffer.getvalue()
                    
                    if len(content) <= max_size:
                        with open(thumbnail_path, "wb") as f:
                            f.write(content)
                        return thumbnail_path, {
                            "filename": thumbnail_filename,
                            "size": len(content),
                            "width": img.width,
                            "height": img.height
                        }
                
                # 如果所有质量都不行，直接保存
                img.save(thumbnail_path, format="JPEG" if unique_name.lower().endswith(".jpg") else "PNG", quality=50, optimize=True)
                return thumbnail_path, {
                    "filename": thumbnail_filename,
                    "size": os.path.getsize(thumbnail_path),
                    "width": img.width,
                    "height": img.height
                }
        except Exception as e:
            print(f"生成缩略图失败: {str(e)}")
            return None, None

    def get_image_path(self, filename, is_thumbnail=False):
        """
        获取图片路径
        
        Args:
            filename: 文件名
            is_thumbnail: 是否为缩略图
            
        Returns:
            str: 图片路径
        """
        if is_thumbnail:
            return str(self.thumbnail_dir / filename)
        else:
            return str(self.original_dir / filename)
