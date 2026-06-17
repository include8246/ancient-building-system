<!-- UserManage.vue —— 用户管理（仅管理员可见） -->
<template>
  <div>
    <div class="page-card">
      <div class="page-title">用户管理</div>

      <el-table :data="tableData" v-loading="loading" border stripe style="margin-top:16px">
        <el-table-column prop="id"          label="ID"    width="70"  align="center" />
        <el-table-column prop="username"    label="用户名"  min-width="140" />
        <el-table-column prop="phone"       label="手机号"  width="140" />
        <el-table-column prop="role"        label="角色"   width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'info'" size="small" effect="plain">
              {{ row.role === 'admin' ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="注册时间"  width="180" align="center" />
        <el-table-column label="操作" width="200" align="center" fixed="right">
          <template #default="{ row }">
            <template v-if="row.id !== currentUserId">
              <el-button
                size="small"
                :type="row.role === 'admin' ? 'warning' : 'success'"
                text
                @click="toggleRole(row)"
              >
                {{ row.role === 'admin' ? '降为普通用户' : '升为管理员' }}
              </el-button>
              <el-button size="small" type="danger" text @click="handleDelete(row)">
                <el-icon><Delete /></el-icon> 删除
              </el-button>
            </template>
            <el-tag v-else size="small" type="info" effect="plain">当前账号</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userManageApi } from '../api/index.js'

const loading = ref(false)
const tableData = ref([])
const currentUserId = JSON.parse(localStorage.getItem('userInfo') || '{}').id

async function loadData() {
  loading.value = true
  try {
    const res = await userManageApi.list()
    tableData.value = res.data || []
  } finally {
    loading.value = false
  }
}

async function toggleRole(row) {
  const newRole = row.role === 'admin' ? 'user' : 'admin'
  const label   = newRole === 'admin' ? '升为管理员' : '降为普通用户'
  await ElMessageBox.confirm(
    `确认将「${row.username}」${label}？`, '确认操作',
    { type: 'warning', confirmButtonText: '确认', cancelButtonText: '取消' }
  )
  await userManageApi.updateRole(row.id, { role: newRole })
  ElMessage.success(`已${label}`)
  loadData()
}

async function handleDelete(row) {
  await ElMessageBox.confirm(
    `确认删除用户「${row.username}」？此操作不可撤销。`, '警告',
    { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
  )
  await userManageApi.delete(row.id)
  ElMessage.success('用户已删除')
  loadData()
}

onMounted(loadData)
</script>
