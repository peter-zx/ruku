#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查Excel文件G列的内容
"""

import openpyxl


def check_g_column(excel_file):
    """
    检查Excel文件G列的内容
    
    Args:
        excel_file: Excel文件路径
    """
    try:
        wb = openpyxl.load_workbook(excel_file)
        ws = wb.active
        
        print(f"检查文件: {excel_file}")
        print(f"总行数: {ws.max_row}")
        print("\nG列内容:")
        
        for row in range(2, ws.max_row + 1):
            cell_value = ws.cell(row, 7).value
            print(f"第 {row} 行: {cell_value}")
            
        wb.close()
        
    except Exception as e:
        print(f"错误: {str(e)}")


if __name__ == "__main__":
    excel_file = r"C:\Users\Administrator\Desktop\execl\products_20260320_183856.xlsx"
    check_g_column(excel_file)
