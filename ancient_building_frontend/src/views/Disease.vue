<!-- Disease.vue —— 病害管理：记录列表 + 图片预览 + 新增/删除 -->
<template>
  <div>
    <div class="page-card">
      <div class="page-title">病害管理</div>

      <div class="toolbar">
        <div class="toolbar-left">
          <el-select v-model="filters.component_id" placeholder="选择构件" clearable filterable style="width:180px" @change="loadData">
            <el-option v-for="c in componentOptions" :key="c.id" :label="`${c.code} - ${c.name}`" :value="c.id" />
          </el-select>
          <el-select v-model="filters.type" placeholder="病害类型" clearable style="width:130px" @change="loadData">
            <el-option v-for="t in typeOptions" :key="t" :label="t" :value="t" />
          </el-select>
          <el-select v-model="filters.severity" placeholder="严重程度" clearable style="width:120px" @change="loadData">
            <el-option v-for="s in severityOptions" :key="s" :label="s" :value="s" />
          </el-select>
          <el-button type="primary" @click="loadData">
            <el-icon><Search /></el-icon> 查询
          </el-button>
        </div>
        <el-button v-if="isAdmin" type="primary" @click="openDialog()">
          <el-icon><Plus /></el-icon> 新增病害记录
        </el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" border stripe style="margin-top:16px">
        <el-table-column prop="id" label="ID" width="70" align="center" />
        <el-table-column prop="component_code" label="构件编码" width="140" />
        <el-table-column prop="component_name" label="构件名称" min-width="120" />
        <el-table-column prop="type" label="病害类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="diseaseTagType(row.type)" size="small">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="severity" label="严重程度" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="severityTagType(row.severity)" size="small" effect="dark">
              {{ row.severity }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="check_date" label="检查日期" width="120" align="center" />
        <el-table-column label="病害照片" width="100" align="center">
          <template #default="{ row }">
            <template v-if="row.photo">
              <el-image
                :src="`/media/${row.photo}`"
                :preview-src-list="[`/media/${row.photo}`]"
                fit="cover"
                style="width:48px;height:40px;border-radius:4px;cursor:pointer"
                preview-teleported
              >
                <template #error>
                  <div style="width:48px;height:40px;background:#EDE4D3;display:flex;align-items:center;justify-content:center;font-size:10px;color:#7A6652">暂无图</div>
                </template>
              </el-image>
            </template>
            <span style="color:#C0B090;font-size:12px">无</span>
          </template>
        </el-table-column>
        <el-table-column prop="detail" label="描述" min-width="180" show-overflow-tooltip />
        <el-table-column label="操作" width="100" align="center" fixed="right">
          <template #default="{ row }">
            <el-button v-if="isAdmin" size="small" type="danger" text @click="handleDelete(row)">
              <el-icon><Delete /></el-icon> 删除
            </el-button>
            <span v-if="!isAdmin" style="color:#C0B090;font-size:12px">仅可查看</span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog
      v-model="dialogVisible"
      title="新增病害记录"
      width="520px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="所属构件" prop="component_id">
          <el-select v-model="form.component_id" placeholder="请选择构件" filterable style="width:100%">
            <el-option v-for="c in componentOptions" :key="c.id" :label="`${c.code} - ${c.name}`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="病害类型" prop="type">
              <el-select v-model="form.type" placeholder="请选择" style="width:100%">
                <el-option v-for="t in typeOptions" :key="t" :label="t" :value="t" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="严重程度" prop="severity">
              <el-select v-model="form.severity" placeholder="请选择" style="width:100%">
                <el-option v-for="s in severityOptions" :key="s" :label="s" :value="s" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="检查日期" prop="check_date">
          <el-date-picker
            v-model="form.check_date"
            type="date"
            placeholder="选择检查日期"
            value-format="YYYY-MM-DD"
            style="width:100%"
          />
        </el-form-item>
        <el-form-item label="照片路径">
          <el-input v-model="form.photo" placeholder="上传后的图片路径，如 diseases/xxx.jpg" />
        </el-form-item>
        <el-form-item label="详细描述">
          <el-input v-model="form.detail" type="textarea" :rows="3" placeholder="描述病害部位、范围、成因等" />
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
import { diseaseApi, componentApi } from '../api/index.js'
import { useUserRole } from '../composables/useUserRole.js'

const { isAdmin } = useUserRole()

const loading = ref(false)
const submitting = ref(false)
const tableData = ref([])
const componentOptions = ref([])

const typeOptions = ['开裂','腐朽','虫蛀','变形','风化','脱落','渗水','污渍','缺失','其他']
const severityOptions = ['轻微','一般','严重','危险']
const severityTagType = (s) => ({ '轻微': 'info', '一般': 'warning', '严重': 'danger', '危险': 'danger' }[s] || '')
const diseaseTagType  = (t) => ({ '开裂':'warning', '腐朽':'danger', '虫蛀':'danger' }[t] || '')

const filters = reactive({ component_id: '', type: '', severity: '' })

async function loadData() {
  loading.value = true
  try {
    const [dRes, cRes] = await Promise.all([
      diseaseApi.list({
        component_id: filters.component_id || undefined,
        type: filters.type || undefined,
        severity: filters.severity || undefined,
      }),
      componentApi.list(),
    ])
    tableData.value = dRes.data || []
    componentOptions.value = cRes.data || []
  } finally { loading.value = false }
}

const dialogVisible = ref(false)
const formRef = ref(null)
const form = reactive({ component_id: '', type: '', severity: '', check_date: '', photo: '', detail: '' })
const rules = {
  component_id: [{ required: true, message: '请选择构件', trigger: 'change' }],
  type: [{ required: true, message: '请选择病害类型', trigger: 'change' }],
  severity: [{ required: true, message: '请选择严重程度', trigger: 'change' }],
  check_date: [{ required: true, message: '请选择检查日期', trigger: 'change' }],
}

function openDialog() {
  Object.assign(form, { component_id: '', type: '', severity: '', check_date: '', photo: '', detail: '' })
  dialogVisible.value = true
  formRef.value?.clearValidate()
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    await diseaseApi.create(form)
    ElMessage.success('病害记录已提交')
    dialogVisible.value = false
    loadData()
  } finally { submitting.value = false }
}

async function handleDelete(row) {
  await ElMessageBox.confirm(
    `确认删除该条病害记录（${row.type}·${row.severity}·${row.check_date}）？`,
    '警告', { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
  )
  await diseaseApi.delete(row.id)
  ElMessage.success('已删除')
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
.toolbar-left { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
</style>
