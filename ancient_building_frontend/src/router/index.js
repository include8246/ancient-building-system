// router/index.js —— 路由配置 + 登录守卫
import { createRouter, createWebHistory } from 'vue-router'
import axios from 'axios'

import Login       from '../views/Login.vue'
import Dashboard   from '../views/Dashboard.vue'
import Building    from '../views/Building.vue'
import Component   from '../views/Component.vue'
import Disease     from '../views/Disease.vue'
import Repair      from '../views/Repair.vue'
import Model3D     from '../views/Model3D.vue'
import UserManage  from '../views/UserManage.vue'
import Layout      from '../components/Layout.vue'

const routes = [
  // 登录页独立（不走 Layout）
  { path: '/login', name: 'Login', component: Login, meta: { public: true } },

  // 主应用（走 Layout 骨架）
  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: Dashboard, meta: { title: '系统首页' } },
      { path: 'building',  name: 'Building',  component: Building,  meta: { title: '建筑管理' } },
      { path: 'component', name: 'Component', component: Component, meta: { title: '构件管理' } },
      { path: 'disease',   name: 'Disease',   component: Disease,   meta: { title: '病害管理' } },
      { path: 'repair',    name: 'Repair',    component: Repair,    meta: { title: '修缮管理' } },
      { path: 'model3d',   name: 'Model3D',   component: Model3D,   meta: { title: '三维可视化' } },
      { path: 'users',     name: 'UserManage', component: UserManage, meta: { title: '用户管理', adminOnly: true } },
    ],
  },

  // 未匹配路由重定向
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// ── 全局路由守卫：未登录跳转 /login，非管理员拦截管理页 ──
router.beforeEach((to) => {
  const userInfo  = localStorage.getItem('userInfo')
  const isLoggedIn = !!userInfo
  if (!to.meta.public && !isLoggedIn) {
    return { name: 'Login' }
  }
  if (to.name === 'Login' && isLoggedIn) {
    return { name: 'Dashboard' }
  }
  if (to.meta.adminOnly) {
    const role = userInfo ? JSON.parse(userInfo).role : ''
    if (role === 'admin') return true
    return axios.get('/api/user/me', { withCredentials: true }).then((res) => {
      const payload = res?.data
      if (payload?.status === 'success' && payload?.data) {
        localStorage.setItem('userInfo', JSON.stringify(payload.data))
        if (payload.data.role === 'admin') return true
      }
      return { name: 'Dashboard' }
    }).catch((error) => {
      if (error?.response?.status === 401) {
        localStorage.removeItem('userInfo')
        return { name: 'Login' }
      }
      return { name: 'Dashboard' }
    })
  }
})

export default router
