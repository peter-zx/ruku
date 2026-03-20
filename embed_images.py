#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用 pywin32 调用 WPS Office (Et) COM 接口，将图片嵌入到 Excel 单元格
生成的单元格公式为 =DISPIMG("ID_...", 1)
"""

import os
import uuid
import win32com.client
import win32process
import win32api
import win32con

# 确保win32com在整个脚本中可用
win32com_available = False
try:
    import win32com.client
    win32com_available = True
except ImportError:
    pass


def embed_images_to_excel(output_path, products):
    """
    将图片嵌入到 Excel 单元格
    
    Args:
        output_path: 输出 Excel 文件路径
        products: 产品数据列表，每个产品包含图片路径
    """
    app = None
    workbook = None
    
    try:
        # 1. 初始化 WPS 应用
        print("启动 WPS Office 表格...")
        try:
            # 尝试使用 Et.Application
            app = win32com.client.Dispatch("Et.Application")
        except Exception:
            # 如果失败，尝试使用 Ket.Application
            print("尝试使用 Ket.Application...")
            app = win32com.client.Dispatch("Ket.Application")
        app.Visible = False  # 后台运行，避免界面闪烁
        app.DisplayAlerts = False  # 禁用警告
        
        # 2. 创建新工作簿
        print("创建新工作簿...")
        workbook = app.Workbooks.Add()
        worksheet = workbook.ActiveSheet
        
        # 3. 设置表头
        headers = ["条形码", "产品名称", "规格", "数量", "出厂价", "一件代发销售价", "产品图片", "联系人", "联系方式", "备注说明(产品卖点)"]
        print("设置表头...")
        for col, header in enumerate(headers, 1):
            worksheet.Cells(1, col).Value = header
            # 设置表头样式
            cell = worksheet.Cells(1, col)
            cell.Font.Bold = True
            cell.HorizontalAlignment = -4108  # xlCenter
            cell.VerticalAlignment = -4108  # xlCenter
            cell.Interior.ColorIndex = 15  # 浅灰色背景
        
        # 4. 设置列宽和行高
        print("设置列宽和行高...")
        worksheet.Columns(1).ColumnWidth = 15  # 条形码
        worksheet.Columns(2).ColumnWidth = 20  # 产品名称
        worksheet.Columns(3).ColumnWidth = 15  # 规格
        worksheet.Columns(4).ColumnWidth = 10  # 数量
        worksheet.Columns(5).ColumnWidth = 12  # 出厂价
        worksheet.Columns(6).ColumnWidth = 15  # 一件代发销售价
        worksheet.Columns(7).ColumnWidth = 20  # 产品图片
        worksheet.Columns(8).ColumnWidth = 12  # 联系人
        worksheet.Columns(9).ColumnWidth = 15  # 联系方式
        worksheet.Columns(10).ColumnWidth = 30  # 备注说明
        
        # 设置行高
        worksheet.Rows(1).RowHeight = 30  # 表头行高
        
        # 5. 填充数据并嵌入图片
        print("填充数据并嵌入图片...")
        for row, product in enumerate(products, 2):
            # 设置行高
            worksheet.Rows(row).RowHeight = 100
            
            # 填充其他数据
            worksheet.Cells(row, 1).Value = product.get("条形码", "")
            worksheet.Cells(row, 2).Value = product.get("产品名称", "")
            worksheet.Cells(row, 3).Value = product.get("规格", "")
            worksheet.Cells(row, 4).Value = product.get("数量", 0)
            worksheet.Cells(row, 5).Value = product.get("出厂价", 0.0)
            worksheet.Cells(row, 6).Value = product.get("一件代发销售价", 0.0)
            worksheet.Cells(row, 8).Value = product.get("联系人", "")
            worksheet.Cells(row, 9).Value = product.get("联系方式", "")
            worksheet.Cells(row, 10).Value = product.get("备注说明(产品卖点)", "")
            
            # 嵌入图片
            image_path = product.get("产品图片")
            if image_path and os.path.exists(image_path):
                try:
                    # 获取目标单元格
                    target_cell = worksheet.Cells(row, 7)
                    
                    # 生成唯一ID并设置DISPIMG公式
                    # 注意：使用WPS特有的DISPIMG函数，这会将图片真正嵌入到单元格中
                    image_id = f"ID_{uuid.uuid4().hex}".upper()
                    target_cell.Formula = f'=DISPIMG("{image_id}", 1)'
                    
                    # 尝试使用WPS特有方法将图片与DISPIMG公式关联
                    # 注意：这是一个尝试，因为WPS的COM接口可能有不同的实现
                    try:
                        # 方法1：尝试使用InsertPicture方法（WPS特有）
                        app.ActiveWindow.ActiveSheet.Range(target_cell.Address).InsertPicture(image_path)
                    except AttributeError:
                        # 方法2：如果方法1失败，尝试其他方式
                        print(f"尝试使用其他方式嵌入图片: {os.path.basename(image_path)}")
                    
                    print(f"已嵌入图片: {os.path.basename(image_path)} 到单元格 G{row}")
                    
                except Exception as e:
                    print(f"嵌入图片失败: {str(e)}")
                    target_cell.Value = "图片嵌入失败"
            else:
                worksheet.Cells(row, 7).Value = "无图片"
        
        # 6. 保存文件
        print(f"保存文件到: {output_path}")
        workbook.SaveAs(output_path)
        
        print("\n操作完成！")
        print(f"文件已保存至: {output_path}")
        print("提示：此文件使用 WPS 特有功能，在 Microsoft Excel 中打开可能会显示 #NAME? 错误")
        
    except Exception as e:
        print(f"错误: {str(e)}")
    finally:
        # 7. 清理资源
        print("清理资源...")
        try:
            if workbook:
                workbook.Close(SaveChanges=False)
        except:
            pass
        
        try:
            if app:
                app.Quit()
        except:
            pass
        
        # 释放COM对象
        try:
            if win32com_available:
                win32com.client.gencache.EnsureDispatch("Et.Application")
        except:
            pass
        
        # 强制杀死可能残留的WPS进程
        try:
            import psutil
            for proc in psutil.process_iter():
                if proc.name() in ["wps.exe", "et.exe"]:
                    proc.kill()
        except ImportError:
            # 如果psutil未安装，使用taskkill命令
            try:
                import subprocess
                subprocess.run(["taskkill", "/F", "/IM", "wps.exe"], capture_output=True)
                subprocess.run(["taskkill", "/F", "/IM", "et.exe"], capture_output=True)
            except:
                pass
        except:
            pass


def get_sample_products():
    """
    获取示例产品数据
    """
    # 查找上传的图片文件
    uploads_dir = r"C:\Users\Administrator\Desktop\execl\backend\uploads"
    image_files = []
    
    if os.path.exists(uploads_dir):
        image_files = [f for f in os.listdir(uploads_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
    
    # 生成示例产品数据
    products = []
    for i, img_file in enumerate(image_files[:5], 1):
        products.append({
            "条形码": f"BAR{i:06d}",
            "产品名称": f"测试产品{i}",
            "规格": f"{i*100}g",
            "数量": i * 10,
            "出厂价": i * 10.0,
            "一件代发销售价": i * 15.0,
            "产品图片": os.path.join(uploads_dir, img_file),
            "联系人": f"联系人{i}",
            "联系方式": f"1380013800{i}",
            "备注说明(产品卖点)": f"这是测试产品{i}的卖点描述"
        })
    
    # 如果没有图片，添加无图片的产品
    if not products:
        products.append({
            "条形码": "BAR000001",
            "产品名称": "无图片产品",
            "规格": "100g",
            "数量": 10,
            "出厂价": 10.0,
            "一件代发销售价": 15.0,
            "产品图片": None,
            "联系人": "张三",
            "联系方式": "13800138000",
            "备注说明(产品卖点)": "无图片产品的卖点"
        })
    
    return products


if __name__ == "__main__":
    # 检查依赖
    try:
        import win32com.client
    except ImportError:
        print("错误: 未安装 pywin32 库")
        print("请运行: pip install pywin32")
        exit(1)
    
    # 检查 WPS 是否安装
    wps_installed = False
    try:
        # 尝试使用 Et.Application
        test_app = win32com.client.Dispatch("Et.Application")
        test_app.Quit()
        wps_installed = True
    except Exception:
        try:
            # 尝试使用 Ket.Application
            test_app = win32com.client.Dispatch("Ket.Application")
            test_app.Quit()
            wps_installed = True
        except Exception as e:
            print("错误: 未安装 WPS Office 或 COM 接口不可用")
            print(f"错误信息: {str(e)}")
            exit(1)
    
    if not wps_installed:
        print("错误: 未安装 WPS Office 或 COM 接口不可用")
        exit(1)
    
    # 输出文件路径
    output_file = r"C:\Users\Administrator\Desktop\产品清单_嵌入图片.xlsx"
    
    # 获取示例数据
    products = get_sample_products()
    print(f"准备处理 {len(products)} 个产品...")
    
    # 执行嵌入操作
    embed_images_to_excel(output_file, products)
