// api/index.js —— 统一 Axios 封装，管理所有后端接口
import axios from 'axios'
import { ElMessage } from 'element-plus'

// ── Axios 实例 ───────────────────────────────────────────
const http = axios.create({
  baseURL: '',   // 开发时走 Vite proxy，生产时配置实际后端地址
  timeout: 10000,
  withCredentials: true,              // 携带 Cookie（session 认证必须）
  headers: { 'Content-Type': 'application/json' },
})

// ── 请求拦截器 ───────────────────────────────────────────
http.interceptors.request.use(
  config => config,
  error => Promise.reject(error)
)

// ── 响应拦截器 ───────────────────────────────────────────
http.interceptors.response.use(
  response => {
    const res = response.data
    if (res.status === 'error') {
      ElMessage.error(res.msg || '操作失败')
      return Promise.reject(res.msg)
    }
    return res   // 返回 { status, msg, data }
  },
  error => {
    if (error.response?.status === 401) {
      ElMessage.warning('登录已过期，请重新登录')
      localStorage.removeItem('userInfo')
      window.location.href = '/login'
    } else if (error.response?.status === 403) {
      ElMessage.error('权限不足')
    } else {
      ElMessage.error(error.response?.data?.msg || '网络请求失败')
    }
    return Promise.reject(error)
  }
)

// ════════════════════════════════════════════════════════
// 用户接口
// ════════════════════════════════════════════════════════
export const userApi = {
  /** 登录 */
  login: (data) => http.post('/api/user/login', data),
  /** 注册 */
  register: (data) => http.post('/api/user/register', data),
  /** 登出 */
  logout: () => http.post('/api/user/logout'),
  /** 当前登录用户 */
  me: () => http.get('/api/user/me'),
}

// ════════════════════════════════════════════════════════
// 用户管理接口（仅管理员）
// ════════════════════════════════════════════════════════
export const userManageApi = {
  /** 用户列表 */
  list: () => http.get('/api/user/list'),
  /** 修改角色 */
  updateRole: (id, data) => http.post(`/api/user/${id}/role`, data),
  /** 删除用户 */
  delete: (id) => http.post(`/api/user/${id}/delete`),
}

// ════════════════════════════════════════════════════════
// 建筑接口
// ════════════════════════════════════════════════════════
export const buildingApi = {
  /** 建筑列表（支持 ?name=&era=&type= 筛选） */
  list: (params) => http.get('/api/building/list', { params }),
  /** ?????? */
  models: () => http.get('/api/building/models'),
  /** 建筑详情 */
  detail: (id) => http.get(`/api/building/${id}/`),
  /** 新增建筑 */
  create: (data) => http.post('/api/building/create', data),
  /** 修改建筑 */
  update: (id, data) => http.post(`/api/building/${id}/update`, data),
  /** 删除建筑 */
  delete: (id) => http.post(`/api/building/${id}/delete`),
}

// ════════════════════════════════════════════════════════
// 构件接口（核心）
// ════════════════════════════════════════════════════════
export const componentApi = {
  /** 构件列表（支持 ?building_id=&type=&material=&code=&name= 筛选） */
  list: (params) => http.get('/api/component/list', { params }),
  /** 构件详情 */
  detail: (id) => http.get(`/api/component/${id}/`),
  /** 新增构件 */
  create: (data) => http.post('/api/component/create', data),
  /** 修改构件 */
  update: (id, data) => http.post(`/api/component/${id}/update`, data),
  /** 删除构件 */
  delete: (id) => http.post(`/api/component/${id}/delete`),
}

// ════════════════════════════════════════════════════════
// 病害接口
// ════════════════════════════════════════════════════════
export const diseaseApi = {
  /** 病害列表（?component_id=&type=&severity=） */
  list: (params) => http.get('/api/disease/list', { params }),
  /** 病害详情 */
  detail: (id) => http.get(`/api/disease/${id}/`),
  /** 新增病害记录 */
  create: (data) => http.post('/api/disease/create', data),
  /** 删除病害记录 */
  delete: (id) => http.post(`/api/disease/${id}/delete`),
}

// ════════════════════════════════════════════════════════
// 修缮接口
// ════════════════════════════════════════════════════════
export const repairApi = {
  /** 修缮列表（?component_id=&operator_id=&method=） */
  list: (params) => http.get('/api/repair/list', { params }),
  /** 修缮详情 */
  detail: (id) => http.get(`/api/repair/${id}/`),
  /** 新增修缮记录 */
  create: (data) => http.post('/api/repair/create', data),
  /** 删除修缮记录 */
  delete: (id) => http.post(`/api/repair/${id}/delete`),
}
