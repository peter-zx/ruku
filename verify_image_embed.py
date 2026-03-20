#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证图片是否正确嵌入到Excel单元格中
"""

import os
import win32com.client


def verify_image_embed(excel_file):
    """
    验证Excel文件中的图片嵌入情况
    
    Args:
        excel_file: Excel文件路径
    """
    if not os.path.exists(excel_file):
        print(f"错误: 文件 {excel_file} 不存在")
        return
    
    app = None
    workbook = None
    
    try:
        # 启动WPS应用
        print("启动 WPS Office 表格...")
        try:
            app = win32com.client.Dispatch("Et.Application")
        except Exception:
            app = win32com.client.Dispatch("Ket.Application")
        app.Visible = True
        
        # 打开工作簿
        print(f"打开文件: {excel_file}")
        workbook = app.Workbooks.Open(excel_file)
        worksheet = workbook.ActiveSheet
        
        # 检查表头
        headers = []
        for col in range(1, 11):
            headers.append(worksheet.Cells(1, col).Value)
        print(f"表头: {headers}")
        
        # 检查数据行
        print("\n检查数据行:")
        row = 2
        while worksheet.Cells(row, 1).Value:
            # 检查图片列
            image_cell = worksheet.Cells(row, 7)
            image_formula = image_cell.Formula
            image_value = image_cell.Value
            
            print(f"\n第 {row} 行:")
            print(f"  条形码: {worksheet.Cells(row, 1).Value}")
            print(f"  产品名称: {worksheet.Cells(row, 2).Value}")
            print(f"  产品图片单元格公式: {image_formula}")
            print(f"  产品图片单元格值: {image_value}")
            
            # 检查是否为DISPIMG公式
            if "DISPIMG" in image_formula:
                print("  ✓ 包含DISPIMG公式")
            else:
                print("  ✗ 未包含DISPIMG公式")
            
            row += 1
        
        print("\n验证完成！")
        print("提示：在WPS中打开文件查看图片是否正确嵌入")
        
    except Exception as e:
        print(f"错误: {str(e)}")
    finally:
        # 清理资源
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


if __name__ == "__main__":
    # 检查依赖
    try:
        import win32com.client
    except ImportError:
        print("错误: 未安装 pywin32 库")
        print("请运行: pip install pywin32")
        exit(1)
    
    # 要验证的文件路径
    excel_file = r"C:\Users\Administrator\Desktop\产品清单_嵌入图片.xlsx"
    
    # 执行验证
    verify_image_embed(excel_file)
