import requests
import os

# Test adding a product with an existing image
url = 'http://localhost:9132/api/products'

data = {
    '产品名称': '测试产品2',
    '规格': '测试规格',
    '数量': '1',
    '出厂价': '100',
    '一件代发销售价': '120',
    '联系人': '测试联系人',
    '联系方式': '1234567890',
    '备注说明': '测试产品备注',
    'image_filename': '48cf2f0156294d078a59e39ae12eff9c.jpg'
}

print('Sending data:', data)

response = requests.post(url, data=data)
print('Response status code:', response.status_code)
print('Response content:', response.json())

# Test getting all products to see if the image is stored
products_url = 'http://localhost:9132/api/products'
products_response = requests.get(products_url)
print('\nAll products:')
for product in products_response.json()['data']:
    print(f"Product {product['序号']}: {product['产品名称']}, Image: {product['产品图片']}")
