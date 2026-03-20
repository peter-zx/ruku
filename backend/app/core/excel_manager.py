# -*- coding: utf-8 -*-
import os
import threading
import shutil
from typing import Optional
from pathlib import Path

import openpyxl
from openpyxl.drawing.image import Image as XlImage
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill


class ExcelManager:
    """Excel 文件管理器 - 负责所有读写操作，使用线程锁保证并发安全"""

    HEADERS = [
        "序号", "产品名称", "规格", "数量", "出厂价",
        "一件代发销售价", "产品图片", "联系人", "联系方式",
        "备注说明(产品卖点)"
    ]

    IMG_WIDTH = 120
    IMG_HEIGHT = 120
    ROW_HEIGHT_FOR_IMG = 100

    def __init__(self, excel_path: str, uploads_dir: str):
        self.excel_path = Path(excel_path)
        self.uploads_dir = Path(uploads_dir)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._ensure_file()

    def _ensure_file(self):
        """确保 Excel 文件存在且格式正确"""
        if not self.excel_path.exists():
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Sheet1"
            for col_idx, header in enumerate(self.HEADERS, 1):
                cell = ws.cell(row=1, column=col_idx, value=header)
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal="center")
            self._style_header(ws)
            wb.save(str(self.excel_path))

    @staticmethod
    def _style_header(ws):
        """表头样式"""
        header_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        thin_border = Border(
            left=Side(style="thin"), right=Side(style="thin"),
            top=Side(style="thin"), bottom=Side(style="thin")
        )
        for col_idx in range(1, 11):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.border = thin_border
        ws.column_dimensions["A"].width = 8
        ws.column_dimensions["B"].width = 20
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 8
        ws.column_dimensions["E"].width = 12
        ws.column_dimensions["F"].width = 18
        ws.column_dimensions["G"].width = 18
        ws.column_dimensions["H"].width = 12
        ws.column_dimensions["I"].width = 15
        ws.column_dimensions["J"].width = 25

    def load_products(self) -> list[dict]:
        """读取全部产品数据"""
        with self._lock:
            wb = openpyxl.load_workbook(str(self.excel_path))
            ws = wb.active
            products = []
            for row_idx in range(2, ws.max_row + 1):
                row_data = {}
                has_data = False
                for col_idx, header in enumerate(self.HEADERS, 1):
                    val = ws.cell(row=row_idx, column=col_idx).value
                    row_data[header] = val
                    if val is not None and header != "序号":
                        has_data = True
                if has_data:
                    products.append(row_data)
            wb.close()
            return products

    def _write_all(self, products: list[dict]):
        """将产品列表完整写入 Excel（带图片嵌入），保留所有图片"""
        wb = openpyxl.load_workbook(str(self.excel_path))
        ws = wb.active

        # 保存现有嵌入图片列表（每个图片的 anchor 信息）
        existing_images = list(ws._images) if hasattr(ws, '_images') and ws._images else []

        # 清除旧数据行（但保留现有图片锚点，它们会随单元格走）
        for row_idx in range(2, ws.max_row + 1):
            for col_idx in range(1, 11):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.value = None
                cell.font = Font()
                cell.fill = PatternFill()
            ws.row_dimensions[row_idx].height = None

        # 清除旧图片（后面重新添加所有图片）
        ws._images = []

        # 写入新数据
        thin_border = Border(
            left=Side(style="thin"), right=Side(style="thin"),
            top=Side(style="thin"), bottom=Side(style="thin")
        )

        # 先把所有行对应的图片文件名映射好
        # 格式: {row_idx: image_filename}
        img_anchors = {}  # {row_idx: XlImage}
        for xl_img in existing_images:
            # openpyxl 图片的 anchor 可能是 OffsetAnchor，提取行号
            try:
                anchor = xl_img.anchor
                if hasattr(anchor, '_from') and hasattr(anchor, 'to'):
                    # 获取图片左上角所在的单元格
                    from openpyxl.utils import get_column_letter, column_index_from_string
                    cell_addr = anchor._from.cell
                    if cell_addr:
                        row_num = int(cell_addr.row) if isinstance(cell_addr.row, str) else cell_addr.row
                        if row_num >= 2:
                            img_anchors[row_num] = xl_img
            except Exception:
                pass

        for i, product in enumerate(products):
            row_idx = i + 2
            product["序号"] = i + 1
            for col_idx, header in enumerate(self.HEADERS, 1):
                val = product.get(header)
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.border = thin_border
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

            # 嵌入图片：优先用新上传的图片文件，其次用原来该行已嵌入的图片
            image_filename = product.get("产品图片")
            img_to_embed = None

            if image_filename:
                img_path = self.uploads_dir / image_filename
                if img_path.exists():
                    try:
                        img_to_embed = XlImage(str(img_path))
                        img_to_embed.width = self.IMG_WIDTH
                        img_to_embed.height = self.IMG_HEIGHT
                    except Exception:
                        img_to_embed = None

            # 如果没有新图片文件，但该行原来有嵌入图片，则复用
            if img_to_embed is None and row_idx in img_anchors:
                img_to_embed = img_anchors[row_idx]

            if img_to_embed is not None:
                ws.add_image(img_to_embed, f"G{row_idx}")
                ws.row_dimensions[row_idx].height = self.ROW_HEIGHT_FOR_IMG

        # 保存（tmp 文件策略避免被占用）
        tmp_path = str(self.excel_path) + ".tmp"
        wb.save(tmp_path)
        try:
            import os as _os
            _os.replace(tmp_path, str(self.excel_path))
        except OSError:
            # 如果文件被占用，尝试直接保存
            try:
                wb.save(str(self.excel_path))
            except Exception:
                pass
        finally:
            wb.close()
            # 清理临时文件
            import os as _os
            try:
                if _os.path.exists(tmp_path):
                    _os.remove(tmp_path)
            except OSError:
                pass

    def add_product(self, product: dict) -> dict:
        """添加产品"""
        with self._lock:
            products = self._load_unlocked()
            products.append(product)
            self._write_all(products)
            product["序号"] = len(products)
            return product

    def update_product(self, index: int, product: dict) -> Optional[dict]:
        """更新产品 (index 从 0 开始)"""
        with self._lock:
            products = self._load_unlocked()
            if index < 0 or index >= len(products):
                return None
            old_image = products[index].get("产品图片")
            # 保留旧图片：新产品没有图片文件名时
            new_img = product.get("产品图片")
            if not new_img and old_image:
                product["产品图片"] = old_image
            products[index] = product
            self._write_all(products)
            product["序号"] = index + 1
            return product

    def delete_product(self, index: int) -> bool:
        """删除产品"""
        with self._lock:
            products = self._load_unlocked()
            if index < 0 or index >= len(products):
                return False
            products.pop(index)
            self._write_all(products)
            return True

    def batch_import(self, new_products: list[dict]) -> int:
        """批量导入产品"""
        with self._lock:
            products = self._load_unlocked()
            before = len(products)
            products.extend(new_products)
            self._write_all(products)
            return len(products) - before

    def parse_import_file(self, file_path: str) -> list[dict]:
        """解析导入的 Excel/CSV 文件"""
        ext = Path(file_path).suffix.lower()
        if ext == ".xlsx":
            return self._parse_excel(file_path)
        elif ext == ".csv":
            return self._parse_csv(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {ext}")

    def _parse_excel(self, file_path: str) -> list[dict]:
        wb = openpyxl.load_workbook(file_path)
        ws = wb.active

        # 尝试读取表头映射
        header_map = {}
        for col_idx in range(1, ws.max_column + 1):
            val = ws.cell(row=1, column=col_idx).value
            if val:
                for header in self.HEADERS:
                    if str(val).strip() in (header, header.replace("(产品卖点)", "").strip()):
                        header_map[header] = col_idx
                        break

        # 如果没有匹配到表头，使用位置映射
        if not header_map and ws.max_column >= len(self.HEADERS):
            for i, header in enumerate(self.HEADERS):
                header_map[header] = i + 1
        elif not header_map:
            header_map = {self.HEADERS[i]: i + 1 for i in range(min(ws.max_column, len(self.HEADERS)))}

        products = []
        for row_idx in range(2, ws.max_row + 1):
            row_data = {}
            has_name = False
            for header, col_idx in header_map.items():
                val = ws.cell(row=row_idx, column=col_idx).value
                row_data[header] = val
                if header == "产品名称" and val:
                    has_name = True
            if has_name:
                # 数据类型转换
                row_data["数量"] = self._safe_int(row_data.get("数量"))
                row_data["出厂价"] = self._safe_float(row_data.get("出厂价"))
                row_data["一件代发销售价"] = self._safe_float(row_data.get("一件代发销售价"))
                row_data["序号"] = None  # 自动编号
                products.append(row_data)

        wb.close()
        return products

    @staticmethod
    def _parse_csv(file_path: str) -> list[dict]:
        import csv
        products = []
        with open(file_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("产品名称"):
                    products.append({
                        "序号": None,
                        "产品名称": row.get("产品名称", "").strip(),
                        "规格": row.get("规格", "").strip(),
                        "数量": ExcelManager._safe_int(row.get("数量")),
                        "出厂价": ExcelManager._safe_float(row.get("出厂价")),
                        "一件代发销售价": ExcelManager._safe_float(row.get("一件代发销售价")),
                        "产品图片": row.get("产品图片", "").strip() or None,
                        "联系人": row.get("联系人", "").strip(),
                        "联系方式": row.get("联系方式", "").strip(),
                        "备注说明(产品卖点)": row.get("备注说明(产品卖点)", row.get("备注说明", "")).strip(),
                    })
        return products

    def _load_unlocked(self) -> list[dict]:
        """无锁读取（内部使用，调用方已持锁）"""
        wb = openpyxl.load_workbook(str(self.excel_path))
        ws = wb.active
        products = []
        for row_idx in range(2, ws.max_row + 1):
            row_data = {}
            has_data = False
            for col_idx, header in enumerate(self.HEADERS, 1):
                val = ws.cell(row=row_idx, column=col_idx).value
                row_data[header] = val
                if val is not None and header != "序号":
                    has_data = True
            if has_data:
                products.append(row_data)
        wb.close()
        return products

    @staticmethod
    def _safe_int(val) -> Optional[int]:
        if val is None:
            return None
        try:
            return int(float(val))
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _safe_float(val) -> Optional[float]:
        if val is None:
            return None
        try:
            return round(float(val), 2)
        except (ValueError, TypeError):
            return None
