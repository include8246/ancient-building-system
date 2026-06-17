<!-- Repair.vue —— 修缮管理：表格列表 + 时间线展示 + 新增/删除 -->
<template>
  <div>
    <div class="mode-bar page-card" style="margin-bottom:16px">
      <div class="mode-info">
        共 <b>{{ tableData.length }}</b> 条修缮记录
      </div>
      <el-radio-group v-model="viewMode" size="small">
        <el-radio-button value="table"><el-icon><List /></el-icon> 表格视图</el-radio-button>
        <el-radio-button value="timeline"><el-icon><Timer /></el-icon> 时间线视图</el-radio-button>
      </el-radio-group>
    </div>

    <div class="page-card">
      <div class="page-title">修缮管理</div>

      <div class="toolbar">
        <div class="toolbar-left">
          <el-select v-model="filters.component_id" placeholder="选择构件" clearable filterable style="width:180px" @change="loadData">
            <el-option v-for="c in componentOptions" :key="c.id" :label="`${c.code} - ${c.name}`" :value="c.id" />
          </el-select>
          <el-select v-model="filters.method" placeholder="修缮方式" clearable style="width:130px" @change="loadData">
            <el-option v-for="m in methodOptions" :key="m" :label="m" :value="m" />
          </el-select>
          <el-button type="primary" @click="loadData">
            <el-icon><Search /></el-icon> 查询
          </el-button>
        </div>
        <el-button v-if="isAdmin" type="primary" @click="openDialog()">
          <el-icon><Plus /></el-icon> 新增修缮记录
        </el-button>
      </div>

      <template v-if="viewMode === 'table'">
        <el-table :data="tableData" v-loading="loading" border stripe style="margin-top:16px">
          <el-table-column prop="id" label="ID" width="70" align="center" />
          <el-table-column prop="component_code" label="构件编码" width="140" />
          <el-table-column prop="component_name" label="构件名称" min-width="120" />
          <el-table-column prop="method" label="修缮方式" width="110" align="center">
            <template #default="{ row }">
              <el-tag type="success" size="small" effect="plain">{{ row.method }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="disease_type" label="关联病害" width="100" align="center">
            <template #default="{ row }">
              <el-tag v-if="row.disease_type" type="warning" size="small">{{ row.disease_type }}</el-tag>
              <span v-else style="color:#C0B090;font-size:12px">预防性</span>
            </template>
          </el-table-column>
          <el-table-column prop="operator_name" label="操作人" width="100" />
          <el-table-column prop="date" label="修缮日期" width="120" align="center" />
          <el-table-column prop="remark" label="备注" min-width="160" show-overflow-tooltip />
          <el-table-column label="操作" width="100" align="center" fixed="right">
            <template #default="{ row }">
              <el-button v-if="isAdmin" size="small" type="danger" text @click="handleDelete(row)">
                <el-icon><Delete /></el-icon> 删除
              </el-button>
              <span v-if="!isAdmin" style="color:#C0B090;font-size:12px">仅可查看</span>
            </template>
          </el-table-column>
        </el-table>
      </template>

      <template v-else>
        <div class="timeline-wrap" v-loading="loading">
          <el-empty v-if="!tableData.length" description="暂无修缮记录" />
          <el-timeline v-else>
            <el-timeline-item
              v-for="item in tableData"
              :key="item.id"
              :timestamp="item.date"
              placement="top"
              :color="timelineColor(item.method)"
            >
              <div class="tl-card">
                <div class="tl-header">
                  <el-tag type="success" size="small" effect="plain">{{ item.method }}</el-tag>
                  <span class="tl-comp">{{ item.component_name }}（{{ item.component_code }}）</span>
                  <el-tag v-if="item.disease_type" type="warning" size="small">{{ item.disease_type }}</el-tag>
                </div>
                <div class="tl-body" v-if="item.remark">{{ item.remark }}</div>
                <div class="tl-footer">
                  操作人：{{ item.operator_name || '未记录' }}
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>
      </template>
    </div>

    <el-dialog
      v-model="dialogVisible"
      title="新增修缮记录"
      width="520px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="修缮构件" prop="component_id">
          <el-select v-model="form.component_id" placeholder="请选择构件" filterable style="width:100%">
            <el-option v-for="c in componentOptions" :key="c.id" :label="`${c.code} - ${c.name}`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="修缮方式" prop="method">
          <el-select v-model="form.method" placeholder="请选择修缮方式" style="width:100%">
            <el-option v-for="m in methodOptions" :key="m" :label="m" :value="m" />
          </el-select>
        </el-form-item>
        <el-form-item label="修缮日期" prop="date">
          <el-date-picker
            v-model="form.date"
            type="date"
            placeholder="选择修缮日期"
            value-format="YYYY-MM-DD"
            style="width:100%"
          />
        </el-form-item>
        <el-form-item label="关联病害">
          <el-select v-model="form.disease_id" placeholder="可选，关联具体病害记录" clearable filterable style="width:100%">
            <el-option v-for="d in diseaseOptions" :key="d.id" :label="`${d.component_name} - ${d.type}（${d.check_date}）`" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="修缮材料、工艺要求、验收情况等" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { repairApi, componentApi, diseaseApi } from '../api/index.js'
import { useUserRole } from '../composables/useUserRole.js'

const { isAdmin } = useUserRole()

const loading = ref(false)
const submitting = ref(false)
const tableData = ref([])
const componentOptions = ref([])
const diseaseOptions = ref([])
const viewMode = ref('table')

const methodOptions = ['加固','替换','填补','清洁','防腐处理','防虫处理','防水处理','彩绘修复','整体翻修','其他']

const timelineColor = (m) => {
  const map = { '整体翻修':'#8C2F2F', '替换':'#B07040', '加固':'#5C3A21' }
  return map[m] || '#7A6652'
}

const filters = reactive({ component_id: '', method: '' })

async function loadData() {
  loading.value = true
  try {
    const [rRes, cRes, dRes] = await Promise.all([
      repairApi.list({
        component_id: filters.component_id || undefined,
        method: filters.method || undefined,
      }),
      componentApi.list(),
      diseaseApi.list(),
    ])
    tableData.value = rRes.data || []
    componentOptions.value = cRes.data || []
    diseaseOptions.value = dRes.data || []
  } finally { loading.value = false }
}

const dialogVisible = ref(false)
const formRef = ref(null)
const form = reactive({ component_id: '', method: '', date: '', disease_id: null, remark: '' })
const rules = {
  component_id: [{ required: true, message: '请选择修缮构件', trigger: 'change' }],
  method: [{ required: true, message: '请选择修缮方式', trigger: 'change' }],
  date: [{ required: true, message: '请选择修缮日期', trigger: 'change' }],
}

function openDialog() {
  Object.assign(form, { component_id: '', method: '', date: '', disease_id: null, remark: '' })
  dialogVisible.value = true
  formRef.value?.clearValidate()
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    await repairApi.create(form)
    ElMessage.success('修缮记录已提交')
    dialogVisible.value = false
    loadData()
  } finally { submitting.value = false }
}

async function handleDelete(row) {
  await ElMessageBox.confirm(
    `确认删除该修缮记录（${row.method}·${row.date}）？`,
    '警告', { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
  )
  await repairApi.delete(row.id)
  ElMessage.success('已删除')
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
.toolbar-left { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.mode-bar { display: flex; justify-content: space-between; align-items: center; }
.mode-info { font-size: 14px; color: var(--color-text-sub); }
.mode-info b { color: var(--color-primary); }
.timeline-wrap { margin-top: 20px; padding: 0 8px; }
.tl-card { background: var(--color-bg); border: 1px solid var(--color-border); border-radius: 6px; padding: 12px 16px; }
.tl-header { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 6px; }
.tl-comp { font-weight: 600; color: var(--color-primary); font-size: 14px; }
.tl-body { font-size: 13px; color: var(--color-text); margin-bottom: 6px; }
.tl-footer { font-size: 12px; color: var(--color-text-sub); }
</style>
