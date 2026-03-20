<template>
  <div class="app-container">
    <!-- 页眉 -->
    <el-header class="app-header">
      <div class="header-left">
        <h2>产品清单管理系统</h2>
      </div>
      <div class="header-right">
        <span class="stat-item">共 <strong>{{ products.length }}</strong> 条产品</span>
      </div>
    </el-header>

    <!-- 主内容 -->
    <el-main class="app-main">
      <!-- 工具栏 -->
      <div class="toolbar">
        <el-button type="primary" :icon="Plus" @click="openAddDialog">新增产品</el-button>
        <el-button type="success" :icon="Upload" @click="showImportDialog = true">批量导入</el-button>
        <el-button type="warning" :icon="Download" @click="handleExport">导出 Excel</el-button>
        <el-button :icon="Refresh" @click="loadProducts">刷新</el-button>
      </div>

      <!-- 产品表格 -->
      <el-table
        :data="products"
        border
        stripe
        style="width: 100%"
        v-loading="loading"
        :row-class-name="tableRowClassName"
      >
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column label="产品图片" width="130" align="center">
          <template #default="{ row }">
            <img
              v-if="row.image_url"
              :src="row.image_url"
              class="product-img"
              style="width:80px;height:80px;object-fit:cover;border-radius:6px;cursor:pointer;"
              @error="(e) => e.target.style.display = 'none'"
            />
            <span v-else class="no-img">无图片</span>
          </template>
        </el-table-column>
        <el-table-column prop="产品名称" label="产品名称" min-width="160" show-overflow-tooltip />
        <el-table-column prop="规格" label="规格" width="120" show-overflow-tooltip />
        <el-table-column prop="数量" label="数量" width="80" align="right" />
        <el-table-column prop="出厂价" label="出厂价" width="100" align="right">
          <template #default="{ row }">
            <span v-if="row.出厂价 !== null">¥{{ row.出厂价.toFixed(2) }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="一件代发销售价" label="一件代发销售价" width="120" align="right">
          <template #default="{ row }">
            <span v-if="row.一件代发销售价 !== null" class="price-highlight">¥{{ row.一件代发销售价.toFixed(2) }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="联系人" label="联系人" width="100" show-overflow-tooltip />
        <el-table-column prop="联系方式" label="联系方式" width="130" show-overflow-tooltip />
        <el-table-column prop="备注说明(产品卖点)" label="备注说明" min-width="180" show-overflow-tooltip />
        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row, $index }">
            <el-button type="primary" :icon="Edit" size="small" @click="openEditDialog(row, $index)" />
            <el-button type="danger" :icon="Delete" size="small" @click="handleDelete($index)" />
          </template>
        </el-table-column>
      </el-table>
    </el-main>

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑产品' : '新增产品'"
      width="680px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-row :gutter="16">
          <el-col :span="24">
            <el-form-item label="产品名称" prop="产品名称">
              <el-input v-model="form.产品名称" placeholder="必填" maxlength="100" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="规格" prop="规格">
              <el-input v-model="form.规格" placeholder="如：500g/盒" maxlength="50" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="数量" prop="数量">
              <el-input-number v-model="form.数量" :min="0" :precision="0" placeholder="整数" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="出厂价" prop="出厂价">
              <el-input-number v-model="form.出厂价" :min="0" :precision="2" placeholder="元" controls-position="right" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="一件代发销售价" prop="一件代发销售价">
              <el-input-number v-model="form.一件代发销售价" :min="0" :precision="2" placeholder="元" controls-position="right" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系人" prop="联系人">
              <el-input v-model="form.联系人" placeholder="姓名" maxlength="50" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系方式" prop="联系方式">
              <el-input v-model="form.联系方式" placeholder="电话/微信" maxlength="50" />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="产品图片" prop="image">
              <div class="image-upload-area">
                <el-upload
                  class="img-uploader"
                  :show-file-list="false"
                  :before-upload="beforeImageUpload"
                  :http-request="handleImageUpload"
                  accept="image/*"
                >
                  <img v-if="form.imageUrl" :src="form.imageUrl" class="uploaded-img" />
                  <el-icon v-else class="img-uploader-icon"><Plus /></el-icon>
                </el-upload>
                <div class="upload-tip" v-if="!form.imageUrl">
                  <span>支持 JPG/PNG/GIF/BMP/WebP</span>
                  <span>点击上传产品图片</span>
                </div>
                <el-button v-if="form.imageUrl" type="danger" size="small" @click="removeImage">删除图片</el-button>
              </div>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="备注说明" prop="备注说明">
              <el-input v-model="form.备注说明" type="textarea" :rows="3" placeholder="产品卖点、特性等" maxlength="500" show-word-limit />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">{{ isEdit ? '保存修改' : '确认添加' }}</el-button>
      </template>
    </el-dialog>

    <!-- 批量导入弹窗 -->
    <el-dialog v-model="showImportDialog" title="批量导入" width="500px">
      <div class="import-area">
        <div class="import-tip-row">
          <el-link type="primary" :href="getTemplateUrl()" :underline="false" :icon="Download" download="导入模板.xlsx">
            下载导入模板
          </el-link>
          <span class="import-tip-text">| 支持 .xlsx/.csv，含表头和示例行，按格式填写即可</span>
        </div>
        <el-upload
          class="import-uploader"
          drag
          :show-file-list="true"
          :limit="1"
          :on-change="handleImportFileChange"
          :auto-upload="false"
          accept=".xlsx,.xls,.csv"
        >
          <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
          <div class="el-upload__text">拖拽文件到此处，或 <em>点击选择</em></div>
          <template #tip>
            <div class="el-upload__tip">支持 Excel (.xlsx/.xls) 和 CSV 格式，文件需包含"产品名称"列</div>
          </template>
        </el-upload>
      </div>
      <template #footer>
        <el-button @click="showImportDialog = false">取消</el-button>
        <el-button type="success" :loading="importing" @click="handleImport" :disabled="!importFile">开始导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Refresh, Upload, UploadFilled, Download } from '@element-plus/icons-vue'
import { getProducts, addProduct, updateProduct, deleteProduct, uploadImage, importProducts, getExportUrl } from './api/index.js'

const products = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const currentIndex = ref(-1)
const formRef = ref(null)
const showImportDialog = ref(false)
const importing = ref(false)
const importFile = ref(null)

const form = reactive({
  产品名称: '',
  规格: '',
  数量: null,
  出厂价: null,
  一件代发销售价: null,
  联系人: '',
  联系方式: '',
  备注说明: '',
  imageUrl: null,
  imageFilename: null,
})

const rules = {
  产品名称: [{ required: true, message: '请输入产品名称', trigger: 'blur' }],
}

onMounted(() => {
  loadProducts()
})

async function loadProducts() {
  loading.value = true
  try {
    const res = await getProducts()
    products.value = res.data.data || []
    ElMessage.success(`已加载 ${products.value.length} 条产品`)
  } catch (e) {
    ElMessage.error('加载产品列表失败: ' + (e.message || e))
  } finally {
    loading.value = false
  }
}

function openAddDialog() {
  isEdit.value = false
  dialogVisible.value = true
}

function openEditDialog(row, index) {
  isEdit.value = true
  currentIndex.value = index
  Object.assign(form, {
    产品名称: row.产品名称 || '',
    规格: row.规格 || '',
    数量: row.数量 ?? null,
    出厂价: row.出厂价 ?? null,
    一件代发销售价: row.一件代发销售价 ?? null,
    联系人: row.联系人 || '',
    联系方式: row.联系方式 || '',
    备注说明: row['备注说明(产品卖点)'] || '',
    imageUrl: row.image_url || null,
    imageFilename: row.产品图片 || null,
  })
  dialogVisible.value = true
}

function resetForm() {
  Object.assign(form, {
    产品名称: '', 规格: '', 数量: null, 出厂价: null,
    一件代发销售价: null, 联系人: '', 联系方式: '',
    备注说明: '', imageUrl: null, imageFilename: null,
  })
  currentIndex.value = -1
  formRef.value?.resetFields()
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitting.value = true
  try {
    const fd = buildFormData()
    if (isEdit.value) {
      await updateProduct(currentIndex.value, fd)
      ElMessage.success('产品已更新')
    } else {
      await addProduct(fd)
      ElMessage.success('产品已添加')
    }
    dialogVisible.value = false
    await loadProducts()
  } catch (e) {
    ElMessage.error((e.response?.data?.detail) || e.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

function buildFormData() {
  const fd = new FormData()
  fd.append('产品名称', form.产品名称 || '')
  fd.append('规格', form.规格 || '')
  if (form.数量 !== null) fd.append('数量', form.数量)
  if (form.出厂价 !== null) fd.append('出厂价', form.出厂价)
  if (form.一件代发销售价 !== null) fd.append('一件代发销售价', form.一件代发销售价)
  fd.append('联系人', form.联系人 || '')
  fd.append('联系方式', form.联系方式 || '')
  fd.append('备注说明', form.备注说明 || '')
  if (form.imageFilename) fd.append('image_filename', form.imageFilename)
  if (form._uploadFile) fd.append('image', form._uploadFile)
  return fd
}

async function handleDelete(index) {
  try {
    await ElMessageBox.confirm('确定要删除该产品吗？', '删除确认', { type: 'warning' })
    await deleteProduct(index)
    ElMessage.success('已删除')
    await loadProducts()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '删除失败')
  }
}

function beforeImageUpload(file) {
  const isImage = file.type.startsWith('image/')
  const isLt10M = file.size / 1024 / 1024 < 10
  if (!isImage) ElMessage.error('只能上传图片文件')
  if (!isLt10M) ElMessage.error('图片大小不能超过 10MB')
  return isImage && isLt10M
}

async function handleImageUpload({ file }) {
  form._uploadFile = file
  form.imageUrl = URL.createObjectURL(file)
  try {
    const res = await uploadImage(file)
    form.imageFilename = res.data.data.filename
  } catch (e) {
    ElMessage.error('图片上传失败')
    form.imageUrl = null
    form.imageFilename = null
    form._uploadFile = null
  }
}

function removeImage() {
  form.imageUrl = null
  form.imageFilename = null
  form._uploadFile = null
}

function handleImportFileChange(file) {
  importFile.value = file.raw
}

async function handleImport() {
  if (!importFile.value) {
    ElMessage.warning('请先选择导入文件')
    return
  }
  importing.value = true
  try {
    const res = await importProducts(importFile.value)
    ElMessage.success(res.data.message || '导入成功')
    showImportDialog.value = false
    importFile.value = null
    await loadProducts()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '导入失败')
  } finally {
    importing.value = false
  }
}

function handleExport() {
  const url = getExportUrl()
  const a = document.createElement('a')
  a.href = url
  a.download = '产品清单.xlsx'
  a.click()
}

function getTemplateUrl() {
  return '/api/template'
}

function tableRowClassName({ row }) {
  return ''
}
</script>

<style>
* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'Microsoft YaHei', 'Segoe UI', sans-serif;
  background: #f0f2f5;
}

.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  border-bottom: 1px solid #e8e8e8;
  height: 60px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.app-header h2 {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.stat-item {
  font-size: 14px;
  color: #666;
}

.stat-item strong {
  color: #409eff;
  font-size: 16px;
}

.app-main {
  flex: 1;
  padding: 20px 24px;
}

.toolbar {
  margin-bottom: 16px;
  display: flex;
  gap: 10px;
}

.product-img {
  width: 80px;
  height: 80px;
  border-radius: 6px;
  object-fit: cover;
}

.no-img {
  color: #c0c0c0;
  font-size: 12px;
}

.price-highlight {
  color: #f56c6c;
  font-weight: 600;
}

/* 上传区域 */
.image-upload-area {
  display: flex;
  align-items: center;
  gap: 16px;
}

.img-uploader {
  width: 100px;
  height: 100px;
  border: 1px dashed #d9d9d9;
  border-radius: 8px;
  cursor: pointer;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: border-color 0.2s;
}

.img-uploader:hover { border-color: #409eff; }

.img-uploader-icon {
  font-size: 28px;
  color: #8c939d;
}

.uploaded-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.upload-tip {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: #999;
}

/* 导入区域 */
.import-area {
  padding: 10px 0;
}

.import-uploader {
  width: 100%;
}

.import-tip-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  padding: 8px 12px;
  background: #f0f7ff;
  border-radius: 6px;
  border: 1px solid #d0e3ff;
}

.import-tip-text {
  font-size: 13px;
  color: #666;
}
</style>
