# -*- coding: utf-8 -*-
from pydantic import BaseModel, Field
from typing import Optional


class ProductCreate(BaseModel):
    """创建/更新产品的请求模型"""
    产品名称: str = Field(..., min_length=1, description="产品名称（必填）")
    规格: str = Field(default="", description="规格")
    数量: Optional[int] = Field(default=None, ge=0, description="数量")
    出厂价: Optional[float] = Field(default=None, ge=0, description="出厂价")
    一件代发销售价: Optional[float] = Field(default=None, ge=0, description="一件代发销售价")
    联系人: str = Field(default="", description="联系人")
    联系方式: str = Field(default="", description="联系方式")
    备注说明产品卖点: str = Field(default="", alias="备注说明(产品卖点)", description="备注说明")
    image_filename: Optional[str] = Field(default=None, description="已上传的图片文件名")

    model_config = {"populate_by_name": True}


class ProductResponse(BaseModel):
    """产品响应模型"""
    序号: Optional[int] = None
    产品名称: str = ""
    规格: str = ""
    数量: Optional[int] = None
    出厂价: Optional[float] = None
    一件代发销售价: Optional[float] = None
    产品图片: Optional[str] = None
    image_url: Optional[str] = None
    联系人: str = ""
    联系方式: str = ""
    备注说明产品卖点: str = Field(default="", alias="备注说明(产品卖点)")

    model_config = {"populate_by_name": True}


class ApiResponse(BaseModel):
    """通用 API 响应"""
    code: int = 200
    message: str = "success"
    data: Optional[dict | list] = None
