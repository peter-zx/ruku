# -*- coding: utf-8 -*-
"""图片模型"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from ..core.database import Base


class Image(Base):
    """图片模型"""
    __tablename__ = "images"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, comment="关联的产品ID")
    original_filename = Column(String(255), nullable=False, comment="原始文件名")
    stored_filename = Column(String(255), nullable=False, comment="存储的文件名")
    thumbnail_filename = Column(String(255), comment="缩略图文件名")
    original_size = Column(Integer, comment="原始文件大小(字节)")
    thumbnail_size = Column(Integer, comment="缩略图大小(字节)")
    width = Column(Integer, comment="原始宽度")
    height = Column(Integer, comment="原始高度")
    thumbnail_width = Column(Integer, comment="缩略图宽度")
    thumbnail_height = Column(Integer, comment="缩略图高度")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    # 关联关系
    product = relationship("Product", back_populates="images")
