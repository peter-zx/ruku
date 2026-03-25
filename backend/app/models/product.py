# -*- coding: utf-8 -*-
"""产品模型"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from ..core.database import Base


class Product(Base):
    """产品模型"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False, comment="产品名称")
    specification = Column(String(255), comment="规格")
    quantity = Column(Integer, comment="数量")
    factory_price = Column(Float, comment="出厂价")
    drop_ship_price = Column(Float, comment="一件代发销售价")
    contact_person = Column(String(100), comment="联系人")
    contact_phone = Column(String(20), comment="联系方式")
    description = Column(Text, comment="备注说明(产品卖点)")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")

    # 关联关系
    images = relationship("Image", back_populates="product", cascade="all, delete-orphan")
