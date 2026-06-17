<!-- Building.vue —— 建筑管理：列表 + 搜索 + 新增/编辑/删除 -->
<template>
  <div>
    <div class="page-card">
      <div class="page-title">建筑管理</div>

      <!-- ── 搜索栏 ──────────────────────────────────── -->
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model="filters.name" placeholder="按名称搜索" clearable style="width:180px" @change="loadData">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-select v-model="filters.era" placeholder="选择年代" clearable style="width:130px" @change="loadData">
            <el-option v-for="e in eraOptions" :key="e" :label="e" :value="e" />
          </el-select>
          <el-select v-model="filters.type" placeholder="建筑类型" clearable style="width:130px" @change="loadData">
            <el-option v-for="t in typeOptions" :key="t" :label="t" :value="t" />
          </el-select>
          <el-button type="primary" @click="loadData"><el-icon><Search /></el-icon> 查询</el-button>
        </div>
        <el-button v-if="isAdmin" type="primary" @click="openDialog()">
          <el-icon><Plus /></el-icon> 新增建筑
        </el-button>
      </div>

      <!-- ── 表格 ───────────────────────────────────── -->
      <el-table :data="tableData" v-loading="loading" border stripe style="margin-top:16px">
        <el-table-column prop="id"          label="ID"   width="70"  align="center" />
        <el-table-column prop="name"        label="建筑名称" min-width="140" />
        <el-table-column prop="era"         label="年代"  width="90"  align="center">
          <template #default="{ row }">
            <el-tag type="warning" size="small" effect="plain">{{ row.era }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="type"        label="类型"  width="90"  align="center">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="address"     label="地址"  min-width="180" show-overflow-tooltip />
        <el-table-column prop="description" label="描述"  min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="160" align="center" fixed="right">
          <template #default="{ row }">
            <el-button v-if="isAdmin" size="small" type="primary" text @click="openDialog(row)">
              <el-icon><Edit /></el-icon> 编辑
            </el-button>
            <el-button v-if="isAdmin" size="small" type="danger" text @click="handleDelete(row)">
              <el-icon><Delete /></el-icon> 删除
            </el-button>
            <span v-if="!isAdmin" style="color:#C0B090;font-size:12px">仅可查看</span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- ── 新增/编辑弹窗 ──────────────────────────── -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑建筑' : '新增建筑'"
      width="520px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="建筑名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入建筑名称" />
        </el-form-item>
        <el-form-item label="历史年代" prop="era">
          <el-select v-model="form.era" placeholder="选择年代" style="width:100%">
            <el-option v-for="e in eraOptions" :key="e" :label="e" :value="e" />
          </el-select>
        </el-form-item>
        <el-form-item label="建筑类型" prop="type">
          <el-select v-model="form.type" placeholder="选择类型" style="width:100%">
            <el-option v-for="t in typeOptions" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
        <el-form-item label="地址" prop="address">
          <el-input v-model="form.address" placeholder="请输入地址" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="建筑历史背景、保护等级等" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { buildingApi } from '../api/index.js'
import { useUserRole } from '../composables/useUserRole.js'

const { isAdmin } = useUserRole()

const loading    = ref(false)
const submitting = ref(false)
const tableData  = ref([])

// 筛选条件
const filters = reactive({ name: '', era: '', type: '' })

// 枚举选项
const eraOptions  = ['先秦','汉','唐','宋','元','明','清','近现代','其他']
const typeOptions = ['宫殿','庙宇','园林','民居','城楼','塔','桥','其他']

// 弹窗
const dialogVisible = ref(false)
const isEdit        = ref(false)
const formRef       = ref(null)
const form = reactive({ id: null, name: '', era: '', type: '', address: '', description: '' })
const rules = {
  name:    [{ required: true, message: '请输入建筑名称', trigger: 'blur' }],
  era:     [{ required: true, message: '请选择年代',     trigger: 'change' }],
  type:    [{ required: true, message: '请选择类型',     trigger: 'change' }],
  address: [{ required: true, message: '请输入地址',     trigger: 'blur' }],
}

// 加载数据
async function loadData() {
  loading.value = true
  try {
    const res = await buildingApi.list({
      name: filters.name || undefined,
      era:  filters.era  || undefined,
      type: filters.type || undefined,
    })
    tableData.value = res.data || []
  } finally { loading.value = false }
}

// 打开弹窗
function openDialog(row = null) {
  isEdit.value = !!row
  if (row) {
    Object.assign(form, row)
  } else {
    Object.assign(form, { id: null, name: '', era: '', type: '', address: '', description: '' })
  }
  dialogVisible.value = true
  formRef.value?.clearValidate()
}

// 提交
async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value) {
      await buildingApi.update(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await buildingApi.create(form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } finally { submitting.value = false }
}

// 删除
async function handleDelete(row) {
  await ElMessageBox.confirm(`确认删除「${row.name}」？删除后该建筑下所有构件数据将一并删除。`, '警告', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消',
  })
  await buildingApi.delete(row.id)
  ElMessage.success('已删除')
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}
.toolbar-left { display: flex; gap: 10px; flex-wrap: wrap; }
</style>
