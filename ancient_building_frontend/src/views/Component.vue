<!-- Component.vue —— 构件管理（核心页面）：多条件筛选 + 分页 + CRUD -->
<template>
  <div>
    <div class="page-card">
      <div class="page-title">构件管理</div>

      <!-- ── 搜索 & 筛选栏 ──────────────────────────── -->
      <div class="toolbar">
        <div class="toolbar-left">
          <el-select v-model="filters.building_id" placeholder="选择建筑" clearable style="width:160px" @change="handleFilter">
            <el-option v-for="b in buildingOptions" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
          <el-select v-model="filters.type" placeholder="构件类型" clearable style="width:130px" @change="handleFilter">
            <el-option v-for="t in typeOptions" :key="t" :label="t" :value="t" />
          </el-select>
          <el-select v-model="filters.material" placeholder="材质" clearable style="width:110px" @change="handleFilter">
            <el-option v-for="m in materialOptions" :key="m" :label="m" :value="m" />
          </el-select>
          <el-input v-model="filters.code" placeholder="编码搜索" clearable style="width:140px" @change="handleFilter">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-input v-model="filters.name" placeholder="名称搜索" clearable style="width:140px" @change="handleFilter">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-button type="primary" @click="handleFilter">
            <el-icon><Search /></el-icon> 查询
          </el-button>
          <el-button @click="resetFilter">重置</el-button>
        </div>
        <el-button v-if="isAdmin" type="primary" @click="openDialog()">
          <el-icon><Plus /></el-icon> 新增构件
        </el-button>
      </div>

      <!-- ── 构件数量统计标签 ───────────────────────── -->
      <div class="type-summary" v-if="typeSummary.length">
        <el-tag
          v-for="s in typeSummary"
          :key="s.type"
          size="small"
          effect="plain"
          style="margin-right:6px"
        >{{ s.type }}: {{ s.count }}</el-tag>
      </div>

      <!-- ── 表格 ───────────────────────────────────── -->
      <el-table
        :data="pagedData"
        v-loading="loading"
        border
        stripe
        style="margin-top:14px"
        highlight-current-row
      >
        <el-table-column prop="code"          label="构件编码"   width="150" />
        <el-table-column prop="name"          label="构件名称"   min-width="120" />
        <el-table-column prop="building_name" label="所属建筑"   width="130">
          <template #default="{ row }">
            <el-tag type="warning" size="small" effect="plain">{{ row.building_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="type"     label="类型"   width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="typeTagColor(row.type)" size="small">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="material" label="材质"   width="80" align="center" />
        <el-table-column prop="size_info"  label="尺寸信息"   min-width="120" show-overflow-tooltip />
        <el-table-column prop="coord_xyz"  label="坐标 XYZ"   width="140" show-overflow-tooltip />
        <el-table-column prop="model_path" label="模型路径"   min-width="120" show-overflow-tooltip />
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

      <!-- ── 分页 ───────────────────────────────────── -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="filteredData.length"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          background
        />
      </div>
    </div>

    <!-- ── 新增/编辑弹窗 ──────────────────────────── -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑构件' : '新增构件'"
      width="580px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="所属建筑" prop="building_id">
              <el-select v-model="form.building_id" placeholder="请选择建筑" style="width:100%">
                <el-option v-for="b in buildingOptions" :key="b.id" :label="b.name" :value="b.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="构件编码" prop="code">
              <el-input v-model="form.code" placeholder="如：BJ-001-ZHU-01" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="构件名称" prop="name">
              <el-input v-model="form.name" placeholder="如：东侧第三根檐柱" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="构件类型" prop="type">
              <el-select v-model="form.type" placeholder="请选择" style="width:100%">
                <el-option v-for="t in typeOptions" :key="t" :label="t" :value="t" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="材质" prop="material">
              <el-select v-model="form.material" placeholder="请选择" style="width:100%">
                <el-option v-for="m in materialOptions" :key="m" :label="m" :value="m" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="空间坐标">
              <el-input v-model="form.coord_xyz" placeholder="x,y,z（单位：米）" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="尺寸信息">
          <el-input
            v-model="form.size_info"
            type="textarea" :rows="2"
            placeholder='JSON格式，如 {"height":3.2,"diameter":0.4,"unit":"m"}'
          />
        </el-form-item>
        <el-form-item label="模型路径">
          <el-input v-model="form.model_path" placeholder="三维模型文件路径或 URL（.obj/.glb）" />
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
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { componentApi, buildingApi } from '../api/index.js'
import { useUserRole } from '../composables/useUserRole.js'

const { isAdmin } = useUserRole()

const loading    = ref(false)
const submitting = ref(false)
const allData    = ref([])           // 全量数据（前端分页）
const buildingOptions = ref([])

// ── 枚举 ─────────────────────────────────────────────────
const typeOptions     = ['柱','梁','斗拱','檩','椽','枋','墙体','门窗','台基','屋面','其他']
const materialOptions = ['木','石','砖','琉璃','铜','铁','混合','其他']

// ── 类型标签颜色映射 ──────────────────────────────────────
const typeTagColorMap = { '柱':'','梁':'success','斗拱':'warning','檩':'info','其他':'' }
const typeTagColor = (t) => typeTagColorMap[t] || ''

// ── 筛选 ─────────────────────────────────────────────────
const filters = reactive({ building_id: '', type: '', material: '', code: '', name: '' })
const currentPage = ref(1)
const pageSize    = ref(10)

// 按钮搜索时重置到第一页
function handleFilter() { currentPage.value = 1 }
function resetFilter() {
  Object.assign(filters, { building_id: '', type: '', material: '', code: '', name: '' })
  currentPage.value = 1
}

// 客户端过滤（已从接口拿全量数据，减少频繁请求）
const filteredData = computed(() => {
  return allData.value.filter(c => {
    if (filters.building_id && c.building_id !== filters.building_id) return false
    if (filters.type     && c.type     !== filters.type)               return false
    if (filters.material && c.material !== filters.material)           return false
    if (filters.code     && !c.code.toLowerCase().includes(filters.code.toLowerCase())) return false
    if (filters.name     && !c.name.toLowerCase().includes(filters.name.toLowerCase())) return false
    return true
  })
})

// 分页后数据
const pagedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return filteredData.value.slice(start, start + pageSize.value)
})

// 构件类型统计
const typeSummary = computed(() => {
  const map = {}
  filteredData.value.forEach(c => { map[c.type] = (map[c.type] || 0) + 1 })
  return Object.entries(map).map(([type, count]) => ({ type, count }))
})

// ── 加载数据 ──────────────────────────────────────────────
async function loadData() {
  loading.value = true
  try {
    const [cRes, bRes] = await Promise.all([componentApi.list(), buildingApi.list()])
    allData.value       = cRes.data || []
    buildingOptions.value = bRes.data || []
  } finally { loading.value = false }
}

// ── 弹窗 ─────────────────────────────────────────────────
const dialogVisible = ref(false)
const isEdit        = ref(false)
const formRef       = ref(null)
const form = reactive({
  id: null, building_id: '', code: '', name: '', type: '',
  material: '', size_info: '', coord_xyz: '', model_path: '',
})
const rules = {
  building_id: [{ required: true, message: '请选择所属建筑', trigger: 'change' }],
  code:        [{ required: true, message: '请输入构件编码', trigger: 'blur'   }],
  name:        [{ required: true, message: '请输入构件名称', trigger: 'blur'   }],
  type:        [{ required: true, message: '请选择构件类型', trigger: 'change' }],
  material:    [{ required: true, message: '请选择材质',     trigger: 'change' }],
}

function openDialog(row = null) {
  isEdit.value = !!row
  if (row) {
    Object.assign(form, row)
  } else {
    Object.assign(form, { id: null, building_id: '', code: '', name: '', type: '', material: '', size_info: '', coord_xyz: '', model_path: '' })
  }
  dialogVisible.value = true
  formRef.value?.clearValidate()
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value) {
      await componentApi.update(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await componentApi.create(form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } finally { submitting.value = false }
}

async function handleDelete(row) {
  await ElMessageBox.confirm(
    `确认删除构件「${row.name}（${row.code}）」？删除后其病害与修缮记录将一并删除。`,
    '警告', { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
  )
  await componentApi.delete(row.id)
  ElMessage.success('已删除')
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 10px;
}
.toolbar-left    { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.type-summary    { margin-top: 12px; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
