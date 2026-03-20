#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试导出功能
"""

import requests
import openpyxl
import os


def test_export():
    """
    测试导出功能
    """
    # 导出Excel文件
    url = "http://localhost:9132/api/export"
    response = requests.get(url)
    
    if response.status_code == 200:
        # 保存文件
        output_file = "test_export.xlsx"
        with open(output_file, "wb") as f:
            f.write(response.content)
        
        print(f"导出成功，文件保存为: {output_file}")
        
        # 检查G列内容
        try:
            wb = openpyxl.load_workbook(output_file)
            ws = wb.active
            
            print(f"\n检查文件: {output_file}")
            print(f"总行数: {ws.max_row}")
            print("\nG列内容:")
            
            for row in range(2, ws.max_row + 1):
                cell_value = ws.cell(row, 7).value
                print(f"第 {row} 行: {cell_value}")
                
            wb.close()
            
        except Exception as e:
            print(f"错误: {str(e)}")
    else:
        print(f"导出失败，状态码: {response.status_code}")


if __name__ == "__main__":
    test_export()
