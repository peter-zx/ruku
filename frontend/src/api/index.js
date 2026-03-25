import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:9132/api',
  timeout: 30000,
})

// 添加产品
export function addProduct(formData) {
  return api.post('/products', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 获取全部产品
export function getProducts() {
  return api.get('/products')
}

// 更新产品
export function updateProduct(index, formData) {
  return api.post(`/products/${index}`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 删除产品
export function deleteProduct(index) {
  return api.delete(`/products/${index}`)
}

// 上传图片
export function uploadImage(file) {
  const formData = new FormData()
  formData.append('image', file)
  return api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 批量导入
export function importProducts(file) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 导出产品 Excel（直接下载）
export function getExportUrl() {
  return 'http://localhost:9132/api/export'
}

// 下载导入模板
export function getTemplateUrl() {
  return 'http://localhost:9132/api/template'
}

export default api
