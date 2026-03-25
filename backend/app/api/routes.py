# -*- coding: utf-8 -*-
import os
import uuid
import asyncio
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse

from .schemas import ProductCreate, ApiResponse
from ..core.config import settings
from ..core.database import SessionLocal
from ..models.product import Product
from ..models.image import Image

router = APIRouter(prefix="/api", tags=["products"])


def _product_to_response(product: Product) -> dict:
    """将产品模型转为 API 响应格式"""
    image_url = None
    thumbnail_url = None
    image_filename = None
    
    if product.images:
        image = product.images[0]  # 假设每个产品只有一张图片
        image_filename = image.original_filename
        image_url = f"/uploads/original/{image.stored_filename}"
        if image.thumbnail_filename:
            thumbnail_url = f"/uploads/thumbnail/{image.thumbnail_filename}"
    
    return {
        "序号": product.id,
        "产品名称": product.name,
        "规格": product.specification,
        "数量": product.quantity,
        "出厂价": product.factory_price,
        "一件代发销售价": product.drop_ship_price,
        "产品图片": image_filename,
        "image_url": image_url,
        "thumbnail_url": thumbnail_url,
        "联系人": product.contact_person,
        "联系方式": product.contact_phone,
        "备注说明(产品卖点)": product.description,
    }


@router.get("/products")
async def get_products():
    """获取全部产品列表"""
    db = SessionLocal()
    try:
        products = db.query(Product).all()
        return {
            "code": 200,
            "message": "success",
            "data": [_product_to_response(p) for p in products],
        }
    finally:
        db.close()


@router.post("/products")
async def add_product(
    产品名称: str = Form(...),
    规格: str = Form(default=""),
    数量: Optional[str] = Form(default=None),
    出厂价: Optional[str] = Form(default=None),
    一件代发销售价: Optional[str] = Form(default=None),
    联系人: str = Form(default=""),
    联系方式: str = Form(default=""),
    备注说明: str = Form(default=""),
    image: Optional[UploadFile] = File(default=None),
):
    """新增产品"""
    db = SessionLocal()
    try:
        # 创建产品
        product = Product(
            name=产品名称,
            specification=规格,
            quantity=int(float(数量)) if 数量 else None,
            factory_price=round(float(出厂价), 2) if 出厂价 else None,
            drop_ship_price=round(float(一件代发销售价), 2) if 一件代发销售价 else None,
            contact_person=联系人,
            contact_phone=联系方式,
            description=备注说明,
        )
        
        # 处理图片
        if image:
            content = await image.read()
            image_info = settings.image_processor.process_image(content, image.filename)
            
            # 创建图片记录
            img = Image(
                product_id=product.id,
                original_filename=image_info["original_filename"],
                stored_filename=image_info["stored_filename"],
                thumbnail_filename=image_info["thumbnail_filename"],
                original_size=image_info["original_size"],
                thumbnail_size=image_info["thumbnail_size"],
                width=image_info["width"],
                height=image_info["height"],
                thumbnail_width=image_info["thumbnail_width"],
                thumbnail_height=image_info["thumbnail_height"],
            )
            product.images.append(img)
        
        db.add(product)
        db.commit()
        db.refresh(product)
        
        return {"code": 200, "message": "添加成功", "data": _product_to_response(product)}
    finally:
        db.close()


@router.post("/products/{id}")
async def update_product(
    id: int,
    产品名称: str = Form(...),
    规格: str = Form(default=""),
    数量: Optional[str] = Form(default=None),
    出厂价: Optional[str] = Form(default=None),
    一件代发销售价: Optional[str] = Form(default=None),
    联系人: str = Form(default=""),
    联系方式: str = Form(default=""),
    备注说明: str = Form(default=""),
    image: Optional[UploadFile] = File(default=None),
    keep_image: Optional[str] = Form(default="true"),
):
    """更新产品"""
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == id).first()
        if not product:
            raise HTTPException(status_code=404, detail="产品不存在")
        
        # 更新产品信息
        product.name = 产品名称
        product.specification = 规格
        product.quantity = int(float(数量)) if 数量 else None
        product.factory_price = round(float(出厂价), 2) if 出厂价 else None
        product.drop_ship_price = round(float(一件代发销售价), 2) if 一件代发销售价 else None
        product.contact_person = 联系人
        product.contact_phone = 联系方式
        product.description = 备注说明
        
        # 处理图片
        if image:
            # 删除旧图片
            if product.images:
                old_image = product.images[0]
                # 删除文件
                if old_image.stored_filename:
                    old_path = settings.UPLOADS_DIR / "original" / old_image.stored_filename
                    if old_path.exists():
                        old_path.unlink()
                if old_image.thumbnail_filename:
                    old_thumb_path = settings.UPLOADS_DIR / "thumbnail" / old_image.thumbnail_filename
                    if old_thumb_path.exists():
                        old_thumb_path.unlink()
                db.delete(old_image)
            
            # 处理新图片
            content = await image.read()
            image_info = settings.image_processor.process_image(content, image.filename)
            
            # 创建新图片记录
            new_image = Image(
                product_id=product.id,
                original_filename=image_info["original_filename"],
                stored_filename=image_info["stored_filename"],
                thumbnail_filename=image_info["thumbnail_filename"],
                original_size=image_info["original_size"],
                thumbnail_size=image_info["thumbnail_size"],
                width=image_info["width"],
                height=image_info["height"],
                thumbnail_width=image_info["thumbnail_width"],
                thumbnail_height=image_info["thumbnail_height"],
            )
            product.images.append(new_image)
        elif keep_image == "false" and product.images:
            # 删除旧图片
            old_image = product.images[0]
            # 删除文件
            if old_image.stored_filename:
                old_path = settings.UPLOADS_DIR / "original" / old_image.stored_filename
                if old_path.exists():
                    old_path.unlink()
            if old_image.thumbnail_filename:
                old_thumb_path = settings.UPLOADS_DIR / "thumbnail" / old_image.thumbnail_filename
                if old_thumb_path.exists():
                    old_thumb_path.unlink()
            db.delete(old_image)
        
        db.commit()
        db.refresh(product)
        
        return {"code": 200, "message": "更新成功", "data": _product_to_response(product)}
    finally:
        db.close()


@router.delete("/products/{id}")
async def delete_product(id: int):
    """删除产品"""
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == id).first()
        if not product:
            raise HTTPException(status_code=404, detail="产品不存在")
        
        # 删除关联的图片
        for image in product.images:
            # 删除文件
            if image.stored_filename:
                old_path = settings.UPLOADS_DIR / "original" / image.stored_filename
                if old_path.exists():
                    old_path.unlink()
            if image.thumbnail_filename:
                old_thumb_path = settings.UPLOADS_DIR / "thumbnail" / image.thumbnail_filename
                if old_thumb_path.exists():
                    old_thumb_path.unlink()
        
        db.delete(product)
        db.commit()
        
        return {"code": 200, "message": "删除成功", "data": None}
    finally:
        db.close()


@router.post("/upload")
async def upload_image(image: UploadFile = File(...)):
    """上传图片"""
    content = await image.read()
    image_info = settings.image_processor.process_image(content, image.filename)
    
    return {
        "code": 200, 
        "message": "上传成功", 
        "data": {
            "filename": image_info["original_filename"], 
            "stored_filename": image_info["stored_filename"],
            "thumbnail_filename": image_info["thumbnail_filename"],
            "url": f"/uploads/original/{image_info['stored_filename']}",
            "thumbnail_url": f"/uploads/thumbnail/{image_info['thumbnail_filename']}" if image_info['thumbnail_filename'] else None,
            "size": image_info["original_size"],
            "thumbnail_size": image_info["thumbnail_size"]
        }
    }


@router.get("/export")
async def export_products():
    """导出产品 Excel 文件"""
    db = SessionLocal()
    try:
        products = db.query(Product).all()
        print(f"DEBUG: Number of products: {len(products)}")
        for i, product in enumerate(products):
            image_filename = product.images[0].original_filename if product.images else None
            print(f"DEBUG: Product {i+1}: {product.name}, Image: {image_filename}")

        import datetime
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        export_filename = f"products_{stamp}.xlsx"
        print(f"DEBUG: UPLOADS_DIR: {settings.UPLOADS_DIR}")
        print(f"DEBUG: UPLOADS_DIR exists: {settings.UPLOADS_DIR.exists()}")

        import openpyxl
        from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
        from io import BytesIO
        from fastapi.responses import StreamingResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Sheet1"

        HEADERS = [
            "序号", "产品名称", "规格", "数量", "出厂价",
            "一件代发销售价", "产品图片", "联系人", "联系方式",
            "备注说明(产品卖点)"
        ]

        header_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        thin_border = Border(
            left=Side(style="thin"), right=Side(style="thin"),
            top=Side(style="thin"), bottom=Side(style="thin")
        )
        for col_idx, header in enumerate(HEADERS, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = header_fill
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")

        ws.column_dimensions["A"].width = 8
        ws.column_dimensions["B"].width = 22
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 8
        ws.column_dimensions["E"].width = 12
        ws.column_dimensions["F"].width = 18
        ws.column_dimensions["G"].width = 18
        ws.column_dimensions["H"].width = 12
        ws.column_dimensions["I"].width = 15
        ws.column_dimensions["J"].width = 28

        for i, product in enumerate(products):
            row_idx = i + 2
            # 构建行数据，图片列暂时留空
            row_data = [
                product.id,
                product.name,
                product.specification,
                product.quantity,
                product.factory_price,
                product.drop_ship_price,
                "",  # 图片列留空
                product.contact_person,
                product.contact_phone,
                product.description,
            ]
            for col_idx, val in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.border = thin_border
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

            if product.images:
                image = product.images[0]
                # 使用缩略图
                if image.thumbnail_filename:
                    img_path = settings.UPLOADS_DIR / "thumbnail" / image.thumbnail_filename
                else:
                    img_path = settings.UPLOADS_DIR / "original" / image.stored_filename
                
                print(f"DEBUG: Processing image {image.original_filename} for product {product.name}")
                print(f"DEBUG: Image path: {img_path}")
                print(f"DEBUG: Image path exists: {img_path.exists()}")
                
                if img_path.exists():
                    try:
                        # 生成唯一ID
                        image_id = f"ID_{uuid.uuid4().hex}".upper()
                        # 设置DISPIMG公式（使用value属性）
                        image_cell = ws.cell(row=row_idx, column=7)
                        image_cell.value = f'=DISPIMG("{image_id}", 1)'
                        print(f"DEBUG: Set DISPIMG formula for cell G{row_idx}")
                        ws.row_dimensions[row_idx].height = 100
                        print(f"DEBUG: Image formula added successfully")
                    except Exception as e:
                        print(f"DEBUG: Error adding image formula: {str(e)}")
                        ws.row_dimensions[row_idx].height = 20
                else:
                    print(f"DEBUG: Image path does not exist")
                    ws.row_dimensions[row_idx].height = 20
            else:
                print(f"DEBUG: No image for product {product.name}")
                ws.row_dimensions[row_idx].height = 20

        buf = BytesIO()
        wb.save(buf)
        buf.seek(0)
        wb.close()

        return StreamingResponse(
            buf,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={export_filename}"},
        )
    finally:
        db.close()


@router.get("/template")
async def download_template():
    """下载批量导入空白模板（仅表头）"""
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from io import BytesIO
    from fastapi.responses import StreamingResponse

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    HEADERS = [
        "序号", "产品名称", "规格", "数量", "出厂价",
        "一件代发销售价", "产品图片", "联系人", "联系方式",
        "备注说明(产品卖点)"
    ]

    header_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin")
    )
    for col_idx, header in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = Alignment(horizontal="center", vertical="center")

    ws.column_dimensions["A"].width = 8
    ws.column_dimensions["B"].width = 22
    ws.column_dimensions["C"].width = 15
    ws.column_dimensions["D"].width = 8
    ws.column_dimensions["E"].width = 12
    ws.column_dimensions["F"].width = 18
    ws.column_dimensions["G"].width = 18
    ws.column_dimensions["H"].width = 12
    ws.column_dimensions["I"].width = 15
    ws.column_dimensions["J"].width = 28

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    wb.close()

    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=import_template.xlsx"},
    )


@router.post("/import")
async def import_products(file: UploadFile = File(...)):
    """批量导入产品"""
    # 验证文件类型
    allowed_ext = {".xlsx", ".csv", ".xls"}
    ext = Path(file.filename).suffix.lower()
    if ext not in allowed_ext:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}")

    # 保存临时文件
    tmp_path = settings.UPLOADS_DIR / f"_import_{uuid.uuid4().hex}{ext}"
    with open(str(tmp_path), "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        # 解析Excel文件
        import openpyxl
        wb = openpyxl.load_workbook(str(tmp_path))
        ws = wb.active
        
        # 读取表头
        headers = [cell.value for cell in ws[1]]
        if not headers or "产品名称" not in headers:
            raise ValueError("Excel文件格式不正确，缺少必要的表头")
        
        products = []
        # 从第二行开始读取数据
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:  # 跳过空行
                continue
            
            row_dict = {headers[i]: row[i] for i in range(len(headers))}
            if not row_dict.get("产品名称"):
                continue
            
            products.append(row_dict)
        
        if not products:
            return {"code": 200, "message": "未找到有效数据", "data": {"count": 0}}
        
        # 导入到数据库
        db = SessionLocal()
        try:
            count = 0
            for product_dict in products:
                product = Product(
                    name=product_dict.get("产品名称", ""),
                    specification=product_dict.get("规格", ""),
                    quantity=product_dict.get("数量"),
                    factory_price=product_dict.get("出厂价"),
                    drop_ship_price=product_dict.get("一件代发销售价"),
                    contact_person=product_dict.get("联系人", ""),
                    contact_phone=product_dict.get("联系方式", ""),
                    description=product_dict.get("备注说明(产品卖点)", ""),
                )
                db.add(product)
                count += 1
            
            db.commit()
            return {"code": 200, "message": f"成功导入 {count} 条数据", "data": {"count": count}}
        finally:
            db.close()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        if tmp_path.exists():
            tmp_path.unlink()