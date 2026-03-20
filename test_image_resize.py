#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试图片缩放功能
"""

import os
import requests
from pathlib import Path


def test_image_resize():
    """
    测试图片缩放功能
    """
    # 选择一张大图片进行测试
    test_images = list(Path(r"c:\Users\Administrator\Desktop\execl\photo").glob("*.jpg"))
    if not test_images:
        print("错误: 未找到测试图片")
        return
    
    test_image = test_images[0]
    print(f"测试图片: {test_image.name}")
    print(f"原始大小: {os.path.getsize(test_image) / 1024:.2f} KB")
    
    # 上传图片
    url = "http://localhost:9133/api/upload"
    files = {"image": open(test_image, "rb")}
    
    try:
        response = requests.post(url, files=files)
        if response.status_code == 200:
            result = response.json()
            if result["code"] == 200:
                filename = result["data"]["filename"]
                print(f"上传成功，文件名: {filename}")
                
                # 检查处理后的图片大小
                processed_path = Path(r"c:\Users\Administrator\Desktop\execl\backend\uploads") / filename
                if processed_path.exists():
                    processed_size = os.path.getsize(processed_path) / 1024
                    print(f"处理后大小: {processed_size:.2f} KB")
                    print(f"压缩比例: {processed_size / (os.path.getsize(test_image) / 1024):.2f}x")
                    print("测试成功！")
                else:
                    print("错误: 处理后的图片不存在")
            else:
                print(f"上传失败: {result['message']}")
        else:
            print(f"HTTP错误: {response.status_code}")
    except Exception as e:
        print(f"错误: {str(e)}")


if __name__ == "__main__":
    test_image_resize()
