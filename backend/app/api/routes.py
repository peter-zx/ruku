# -*- coding: utf-8 -*-
import os
import uuid
import shutil
import asyncio
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse

from .schemas import ProductCreate, ApiResponse
from ..core.config import settings

router = APIRouter(prefix="/api", tags=["products"])


def _product_to_response(product: dict) -> dict:
    """将 Excel 行数据转为 API 响应格式"""
    image_filename = product.get("产品图片")
    image_url = None
    if image_filename:
        image_url = f"/uploads/{image_filename}"
    return {
        "序号": product.get("序号"),
        "产品名称": product.get("产品名称", ""),
        "规格": product.get("规格", ""),
        "数量": product.get("数量"),
        "出厂价": product.get("出厂价"),
        "一件代发销售价": product.get("一件代发销售价"),
        "产品图片": image_filename,
        "image_url": image_url,
        "联系人": product.get("联系人", ""),
        "联系方式": product.get("联系方式", ""),
        "备注说明(产品卖点)": product.get("备注说明(产品卖点)", ""),
    }


def _form_to_dict(
    产品名称: str, 规格: str = "", 数量: Optional[str] = None,
    出厂价: Optional[str] = None, 一件代发销售价: Optional[str] = None,
    联系人: str = "", 联系方式: str = "", 备注说明: str = "",
    image_filename: Optional[str] = None,
) -> dict:
    """将表单数据转为产品字典"""
    return {
        "产品名称": 产品名称,
        "规格": 规格,
        "数量": int(float(数量)) if 数量 else None,
        "出厂价": round(float(出厂价), 2) if 出厂价 else None,
        "一件代发销售价": round(float(一件代发销售价), 2) if 一件代发销售价 else None,
        "联系人": 联系人,
        "联系方式": 联系方式,
        "备注说明(产品卖点)": 备注说明,
        "产品图片": image_filename,
        "序号": None,
    }


@router.get("/products")
async def get_products():
    """获取全部产品列表"""
    loop = asyncio.get_event_loop()
    products = await loop.run_in_executor(None, settings.excel_manager.load_products)
    return {
        "code": 200,
        "message": "success",
        "data": [_product_to_response(p) for p in products],
    }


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
    image_filename: Optional[str] = Form(default=None),
    image: Optional[UploadFile] = File(default=None),
):
    """新增产品"""
    if image:
        image_filename = await _save_upload(image)

    product_dict = _form_to_dict(
        产品名称, 规格, 数量, 出厂价, 一件代发销售价,
        联系人, 联系方式, 备注说明, image_filename,
    )

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None, settings.excel_manager.add_product, product_dict
    )
    return {"code": 200, "message": "添加成功", "data": _product_to_response(result)}


@router.post("/products/{index}")
async def update_product(
    index: int,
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
    image_filename = None
    if image:
        image_filename = await _save_upload(image)

    product_dict = _form_to_dict(
        产品名称, 规格, 数量, 出厂价, 一件代发销售价,
        联系人, 联系方式, 备注说明, image_filename,
    )

    if not image_filename and keep_image != "false":
        del product_dict["产品图片"]

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None, settings.excel_manager.update_product, index, product_dict
    )
    if result is None:
        raise HTTPException(status_code=404, detail="产品不存在")
    return {"code": 200, "message": "更新成功", "data": _product_to_response(result)}


@router.delete("/products/{index}")
async def delete_product(index: int):
    """删除产品"""
    loop = asyncio.get_event_loop()
    success = await loop.run_in_executor(
        None, settings.excel_manager.delete_product, index
    )
    if not success:
        raise HTTPException(status_code=404, detail="产品不存在")
    return {"code": 200, "message": "删除成功", "data": None}


@router.post("/upload")
async def upload_image(image: UploadFile = File(...)):
    """上传图片"""
    filename = await _save_upload(image)
    return {"code": 200, "message": "上传成功", "data": {"filename": filename, "url": f"/uploads/{filename}"}}


@router.get("/export")
async def export_products():
    """导出产品 Excel 文件"""
    products = settings.excel_manager.load_products()
    print(f"DEBUG: Number of products: {len(products)}")
    for i, product in enumerate(products):
        image_filename = product.get("产品图片")
        print(f"DEBUG: Product {i+1}: {product.get('产品名称')}, Image: {image_filename}")

    import datetime
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    export_filename = f"products_{stamp}.xlsx"
    print(f"DEBUG: UPLOADS_DIR: {settings.UPLOADS_DIR}")
    print(f"DEBUG: UPLOADS_DIR exists: {settings.UPLOADS_DIR.exists()}")

    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.drawing.image import Image as XlImage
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
            i + 1,
            product.get("产品名称", ""),
            product.get("规格", ""),
            product.get("数量"),
            product.get("出厂价"),
            product.get("一件代发销售价"),
            "",  # 图片列留空
            product.get("联系人", ""),
            product.get("联系方式", ""),
            product.get("备注说明(产品卖点)", ""),
        ]
        for col_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        image_filename = product.get("产品图片")
        if image_filename:
            img_path = settings.UPLOADS_DIR / image_filename
            print(f"DEBUG: Processing image {image_filename} for product {product.get('产品名称')}")
            print(f"DEBUG: Image path: {img_path}")
            print(f"DEBUG: Image path exists: {img_path.exists()}")
            if img_path.exists():
                try:
                    # 生成唯一ID
                    import uuid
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
            print(f"DEBUG: No image filename for product {product.get('产品名称')}")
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
        loop = asyncio.get_event_loop()
        products = await loop.run_in_executor(
            None, settings.excel_manager.parse_import_file, str(tmp_path)
        )
        if not products:
            return {"code": 200, "message": "未找到有效数据", "data": {"count": 0}}

        count = await loop.run_in_executor(
            None, settings.excel_manager.batch_import, products
        )
        return {"code": 200, "message": f"成功导入 {count} 条数据", "data": {"count": count}}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


async def _save_upload(file: UploadFile) -> str:
    """保存上传文件，返回唯一文件名"""
    ext = Path(file.filename).suffix.lower() if file.filename else ".jpg"
    allowed = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"不支持的图片格式: {ext}")

    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = settings.UPLOADS_DIR / filename
    content = await file.read()
    
    # 使用Pillow处理图片，进行缩放和压缩
    from PIL import Image
    from io import BytesIO
    
    try:
        # 打开图片
        img = Image.open(BytesIO(content))
        
        # 设置最大尺寸
        max_width = 800
        max_height = 800
        
        # 计算缩放比例
        width, height = img.size
        if width > max_width or height > max_height:
            ratio = min(max_width / width, max_height / height)
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            # 缩放图片
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # 保存处理后的图片
        with open(str(filepath), "wb") as f:
            if ext in [".jpg", ".jpeg"]:
                # 对于JPEG格式，设置压缩质量
                img.save(f, format="JPEG", quality=85, optimize=True)
            elif ext == ".png":
                # 对于PNG格式，使用压缩
                img.save(f, format="PNG", optimize=True, compress_level=6)
            else:
                # 其他格式直接保存
                img.save(f)
    except Exception as e:
        # 如果处理失败，直接保存原始图片
        print(f"图片处理失败: {str(e)}")
        with open(str(filepath), "wb") as f:
            f.write(content)
    
    return filename
