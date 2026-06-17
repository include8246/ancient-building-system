<!-- Layout.vue —— 整体骨架：左侧导航 + 顶部 Header + 右侧内容区 -->
<template>
  <div class="layout-wrap">

    <!-- ── 左侧导航栏 ─────────────────────────────── -->
    <aside class="sidebar">
      <!-- Logo 区 -->
      <div class="sidebar-logo">
        <div class="logo-icon-wrap">
          <span class="logo-icon">🏯</span>
        </div>
        <div class="logo-text-wrap">
          <span class="logo-text">古建筑管理系统</span>
          <span class="logo-sub">Heritage Management</span>
        </div>
      </div>

      <!-- 菜单项 -->
      <nav class="sidebar-nav">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          active-class="nav-item--active"
        >
          <span class="nav-indicator"></span>
          <el-icon class="nav-icon"><component :is="item.icon" /></el-icon>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>

      <!-- 底部版权 -->
      <div class="sidebar-footer">
        <div class="footer-line"></div>
        <span>© 2025 古建筑信息管理</span>
      </div>
    </aside>

    <!-- ── 右侧主体 ────────────────────────────────── -->
    <div class="main-wrap">

      <!-- 顶部 Header -->
      <header class="header">
        <div class="header-left">
          <div class="breadcrumb">
            <el-icon class="breadcrumb-home"><HomeFilled /></el-icon>
            <span class="breadcrumb-sep">/</span>
            <span class="header-title">{{ currentTitle }}</span>
          </div>
        </div>
        <div class="header-right">
          <div class="user-card">
            <el-avatar :size="32" :style="{ background: 'linear-gradient(135deg, var(--color-accent), var(--color-primary))' }">
              {{ userInfo?.username?.[0]?.toUpperCase() || 'U' }}
            </el-avatar>
            <div class="user-detail">
              <span class="user-name">{{ userInfo?.username || '未知用户' }}</span>
              <el-tag size="small" :type="userInfo?.role === 'admin' ? 'danger' : 'info'" effect="light" class="role-tag">
                {{ userInfo?.role === 'admin' ? '管理员' : '普通用户' }}
              </el-tag>
            </div>
          </div>
          <div class="header-divider"></div>
          <el-button size="small" text class="logout-btn" @click="handleLogout">
            <el-icon><SwitchButton /></el-icon>
            <span>退出</span>
          </el-button>
        </div>
      </header>

      <!-- 内容区 -->
      <main class="content">
        <router-view />
      </main>
    </div>

  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { userApi } from '../api/index.js'

const router = useRouter()
const route  = useRoute()

const userInfo = computed(() => {
  const raw = localStorage.getItem('userInfo')
  return raw ? JSON.parse(raw) : null
})
const isAdmin = computed(() => userInfo.value?.role === 'admin')
const currentTitle = computed(() => route.meta?.title || '系统首页')

const menuItems = computed(() => {
  const items = [
    { path: '/dashboard', label: '系统首页',   icon: 'DataBoard'      },
    { path: '/building',  label: '建筑管理',   icon: 'OfficeBuilding' },
    { path: '/component', label: '构件管理',   icon: 'Grid'           },
    { path: '/disease',   label: '病害管理',   icon: 'Warning'        },
    { path: '/repair',    label: '修缮管理',   icon: 'Tools'          },
    { path: '/model3d',   label: '三维可视化', icon: 'View'           },
  ]
  if (isAdmin.value) {
    items.push({ path: '/users', label: '用户管理', icon: 'User' })
  }
  return items
})

async function handleLogout() {
  await ElMessageBox.confirm('确认退出登录？', '提示', {
    confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning',
  }).catch(() => null)
  try { await userApi.logout() } catch (_) {}
  localStorage.removeItem('userInfo')
  ElMessage.success('已退出登录')
  router.push('/login')
}
</script>

<style scoped>
.layout-wrap {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--color-bg);
}

/* ── 侧边栏 ─────────────────────────────────────────────── */
.sidebar {
  width: 230px;
  flex-shrink: 0;
  background: var(--color-sidebar);
  display: flex;
  flex-direction: column;
  color: #C8B99A;
  position: relative;
  overflow: hidden;
}
/* 侧边栏背景纹理 */
.sidebar::before {
  content: '';
  position: absolute;
  inset: 0;
  background-image:
    radial-gradient(circle at 0% 0%, rgba(255,200,100,0.04) 0%, transparent 60%),
    radial-gradient(circle at 100% 100%, rgba(140,47,47,0.06) 0%, transparent 60%);
  pointer-events: none;
}

/* Logo */
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 22px 18px 18px;
  border-bottom: 1px solid rgba(212,197,169,0.12);
}
.logo-icon-wrap {
  width: 40px; height: 40px;
  background: linear-gradient(135deg, rgba(140,47,47,0.4), rgba(92,58,33,0.6));
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  border: 1px solid rgba(212,197,169,0.15);
  flex-shrink: 0;
}
.logo-icon  { font-size: 20px; }
.logo-text-wrap { display: flex; flex-direction: column; gap: 1px; }
.logo-text  { font-size: 13px; font-weight: 700; color: #F5F0E6; line-height: 1.3; letter-spacing: 0.5px; }
.logo-sub   { font-size: 9px; color: rgba(200,185,154,0.5); letter-spacing: 0.5px; }

/* 菜单 */
.sidebar-nav {
  flex: 1;
  padding: 10px 10px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  color: rgba(200,185,154,0.75);
  text-decoration: none;
  font-size: 13.5px;
  border-radius: 8px;
  transition: all 0.18s;
  position: relative;
  overflow: hidden;
}
.nav-indicator {
  position: absolute;
  left: 0; top: 50%; transform: translateY(-50%);
  width: 3px; height: 0;
  background: var(--color-accent);
  border-radius: 0 2px 2px 0;
  transition: height 0.18s;
}
.nav-item:hover {
  background: rgba(255,255,255,0.06);
  color: #F5F0E6;
}
.nav-item--active {
  background: linear-gradient(135deg, rgba(140,47,47,0.25), rgba(92,58,33,0.20));
  color: #F5F0E6;
  font-weight: 600;
}
.nav-item--active .nav-indicator { height: 20px; }
.nav-icon  { font-size: 16px; flex-shrink: 0; }
.nav-label { font-size: 13.5px; }

/* 底部 */
.sidebar-footer {
  padding: 12px 18px;
  font-size: 11px;
  color: rgba(122,102,82,0.6);
}
.footer-line {
  height: 1px;
  background: linear-gradient(to right, transparent, rgba(212,197,169,0.15), transparent);
  margin-bottom: 10px;
}

/* ── 主体区域 ────────────────────────────────────────────── */
.main-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* Header */
.header {
  height: 60px;
  flex-shrink: 0;
  background: var(--color-card);
  border-bottom: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  box-shadow: 0 1px 8px rgba(92,58,33,0.06);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--color-text-sub);
}
.breadcrumb-home { font-size: 14px; color: var(--color-text-sub); }
.breadcrumb-sep  { font-size: 12px; color: var(--color-border); }
.header-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-primary);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.user-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 12px;
  background: var(--color-bg);
  border-radius: 30px;
  border: 1px solid var(--color-border);
}
.user-detail {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.user-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-text);
  line-height: 1;
}
.role-tag { font-size: 10px !important; padding: 0 5px !important; height: 16px !important; line-height: 16px !important; }
.header-divider {
  width: 1px; height: 22px;
  background: var(--color-border);
}
.logout-btn {
  color: var(--color-text-sub) !important;
  gap: 4px;
  padding: 6px 10px !important;
  border-radius: 7px !important;
}
.logout-btn:hover { color: var(--color-accent) !important; background: rgba(140,47,47,0.06) !important; }

/* 内容区 */
.content {
  flex: 1;
  overflow-y: auto;
  padding: 22px 26px;
  background: var(--color-bg);
}
</style>
