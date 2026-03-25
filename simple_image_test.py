import openpyxl
from openpyxl.drawing.image import Image as XlImage
from pathlib import Path

# Create a simple Excel file with an embedded image
wb = openpyxl.Workbook()
ws = wb.active

# Add some data
ws['A1'] = '产品名称'
ws['B1'] = '产品图片'
ws['A2'] = '测试产品'

# Add an image
image_path = Path('backend/uploads/48cf2f0156294d078a59e39ae12eff9c.jpg')
if image_path.exists():
    img = XlImage(str(image_path))
    img.width = 100
    img.height = 100
    ws.add_image(img, 'B2')
    print(f"成功嵌入图片: {image_path.name}")
else:
    print(f"图片不存在: {image_path}")

# Save the file
output_file = 'simple_image_embed.xlsx'
wb.save(output_file)
print(f"保存文件: {output_file}")
print(f"文件大小: {Path(output_file).stat().st_size} 字节")

if Path(output_file).stat().st_size > 10000:
    print("✓ 图片已成功嵌入")
else:
    print("✗ 图片可能未嵌入")
