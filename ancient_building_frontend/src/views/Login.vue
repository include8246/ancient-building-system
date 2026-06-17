<!-- Login.vue —— 登录 / 注册 -->
<template>
  <div class="login-bg">
    <!-- 装饰背景 -->
    <div class="bg-deco bg-deco-1"></div>
    <div class="bg-deco bg-deco-2"></div>
    <div class="bg-grid"></div>

    <div class="login-wrap">
      <!-- 左侧品牌区 -->
      <div class="brand-side">
        <div class="brand-content">
          <div class="brand-icon">🏯</div>
          <h1 class="brand-title">古建筑应急管理保护的构件级信息管理系统</h1>
          <p class="brand-desc">Ancient Building Component<br>Management System</p>
          <div class="brand-features">
            <div class="feature-item" v-for="f in features" :key="f.text">
              <span class="feature-dot"></span>
              <span>{{ f.text }}</span>
            </div>
          </div>
        </div>
        <div class="brand-bottom">© 2026 古建筑信息管理平台</div>
      </div>

      <!-- 右侧表单卡片 -->
      <div class="login-card">
        <div class="card-header">
          <div class="tab-bar">
            <button class="tab-btn" :class="{ 'tab-btn--active': mode === 'login' }" @click="switchMode('login')">
              登录
            </button>
            <button class="tab-btn" :class="{ 'tab-btn--active': mode === 'register' }" @click="switchMode('register')">
              注册
            </button>
          </div>
        </div>

        <transition name="fade-slide" mode="out-in">
          <!-- 登录表单 -->
          <el-form v-if="mode === 'login'" key="login" ref="loginFormRef" :model="loginForm"
            :rules="loginRules" label-position="top" class="auth-form" @keyup.enter="handleLogin">
            <div class="form-title">欢迎回来</div>
            <div class="form-sub">请输入您的账号信息登录系统</div>

            <el-form-item label="用户名" prop="username">
              <el-input v-model="loginForm.username" placeholder="请输入用户名" :prefix-icon="User" size="large" />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="loginForm.password" type="password" placeholder="请输入密码"
                :prefix-icon="Lock" size="large" show-password />
            </el-form-item>

            <el-button type="primary" size="large" :loading="loginLoading" class="submit-btn" @click="handleLogin">
              <span>登 录</span>
            </el-button>
            <p class="switch-tip">
              还没有账号？<span class="switch-link" @click="switchMode('register')">立即注册</span>
            </p>
          </el-form>

          <!-- 注册表单 -->
          <el-form v-else key="register" ref="registerFormRef" :model="registerForm"
            :rules="registerRules" label-position="top" class="auth-form">
            <div class="form-title">创建账号</div>
            <div class="form-sub">注册后即可使用系统全部功能</div>

            <el-form-item label="用户名" prop="username">
              <el-input v-model="registerForm.username" placeholder="4-20 位字母/数字/下划线"
                :prefix-icon="User" size="large" />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="registerForm.password" type="password" placeholder="6-20 位密码"
                :prefix-icon="Lock" size="large" show-password />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input v-model="registerForm.confirmPassword" type="password" placeholder="请再次输入密码"
                :prefix-icon="Lock" size="large" show-password />
            </el-form-item>
            <el-form-item label="联系电话（选填）" prop="phone">
              <el-input v-model="registerForm.phone" placeholder="请输入手机号" :prefix-icon="Phone" size="large" />
            </el-form-item>

            <el-button type="primary" size="large" :loading="registerLoading" class="submit-btn" @click="handleRegister">
              <span>注 册</span>
            </el-button>
            <p class="switch-tip">
              已有账号？<span class="switch-link" @click="switchMode('login')">返回登录</span>
            </p>
          </el-form>
        </transition>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Phone } from '@element-plus/icons-vue'
import { userApi } from '../api/index.js'

const router = useRouter()
const mode   = ref('login')

const features = [
  { text: '建筑构件分级信息管理' },
  { text: '病害记录与修缮追溯' },
  { text: '三维模型可视化展示' },
  { text: '多角色权限管理系统' },
]

function switchMode(target) {
  mode.value = target
  if (target === 'login')    loginFormRef.value?.clearValidate()
  if (target === 'register') registerFormRef.value?.clearValidate()
}

const loginFormRef = ref(null)
const loginLoading = ref(false)
const loginForm    = reactive({ username: '', password: '' })
const loginRules   = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码',   trigger: 'blur' }],
}

async function handleLogin() {
  const valid = await loginFormRef.value?.validate().catch(() => false)
  if (!valid) return
  loginLoading.value = true
  try {
    const res = await userApi.login({ username: loginForm.username, password: loginForm.password })
    localStorage.setItem('userInfo', JSON.stringify(res.data))
    ElMessage.success('登录成功，欢迎回来！')
    router.push('/dashboard')
  } finally { loginLoading.value = false }
}

const registerFormRef = ref(null)
const registerLoading = ref(false)
const registerForm    = reactive({ username: '', password: '', confirmPassword: '', phone: '', role: 'user' })

function validateConfirm(rule, value, callback) {
  if (!value) callback(new Error('请再次输入密码'))
  else if (value !== registerForm.password) callback(new Error('两次密码不一致'))
  else callback()
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 4, max: 20, message: '用户名长度 4-20 位', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]+$/, message: '只允许字母、数字、下划线', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度 6-20 位', trigger: 'blur' },
  ],
  confirmPassword: [{ required: true, validator: validateConfirm, trigger: 'blur' }],
  phone: [{ pattern: /^$|^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }],
}

async function handleRegister() {
  const valid = await registerFormRef.value?.validate().catch(() => false)
  if (!valid) return
  registerLoading.value = true
  try {
    await userApi.register({ username: registerForm.username, password: registerForm.password, phone: registerForm.phone })
    ElMessage.success('注册成功，请登录')
    loginForm.username = registerForm.username
    loginForm.password = ''
    switchMode('login')
  } finally { registerLoading.value = false }
}
</script>

<style scoped>
/* 背景 */
.login-bg {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #2E1A0D;
  position: relative;
  overflow: hidden;
}
.bg-deco {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
}
.bg-deco-1 {
  width: 500px; height: 500px;
  background: radial-gradient(circle, rgba(140,47,47,0.25), transparent);
  top: -100px; left: -100px;
}
.bg-deco-2 {
  width: 400px; height: 400px;
  background: radial-gradient(circle, rgba(92,58,33,0.3), transparent);
  bottom: -80px; right: 200px;
}
.bg-grid {
  position: absolute;
  inset: 0;
  background-image: linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px);
  background-size: 40px 40px;
  pointer-events: none;
}

/* 整体布局 */
.login-wrap {
  position: relative;
  z-index: 1;
  display: flex;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 32px 80px rgba(0,0,0,0.5);
  width: 900px;
  max-width: calc(100vw - 40px);
}

/* 左侧品牌 */
.brand-side {
  width: 340px;
  flex-shrink: 0;
  background: linear-gradient(160deg, #3A2010 0%, #1E0E06 100%);
  padding: 40px 36px;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(255,255,255,0.06);
  position: relative;
  overflow: hidden;
}
.brand-side::after {
  content: '';
  position: absolute;
  bottom: -60px; right: -60px;
  width: 200px; height: 200px;
  border-radius: 50%;
  border: 40px solid rgba(140,47,47,0.12);
}
.brand-content { flex: 1; }
.brand-icon { font-size: 48px; margin-bottom: 20px; display: block; }
.brand-title {
  font-size: 24px;
  font-weight: 800;
  color: #F5F0E6;
  line-height: 1.4;
  margin-bottom: 10px;
}
.brand-desc {
  font-size: 12px;
  color: rgba(245,240,230,0.35);
  letter-spacing: 0.5px;
  line-height: 1.8;
  margin-bottom: 32px;
}
.brand-features { display: flex; flex-direction: column; gap: 12px; }
.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: rgba(245,240,230,0.65);
}
.feature-dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background: var(--color-accent);
  flex-shrink: 0;
}
.brand-bottom { font-size: 11px; color: rgba(245,240,230,0.25); margin-top: 20px; }

/* 右侧卡片 */
.login-card {
  flex: 1;
  background: #FFFDF8;
  padding: 36px 40px 32px;
  display: flex;
  flex-direction: column;
}

/* Tab */
.card-header { margin-bottom: 28px; }
.tab-bar {
  display: inline-flex;
  background: #F3EDE0;
  border-radius: 10px;
  padding: 4px;
  gap: 4px;
}
.tab-btn {
  padding: 8px 24px;
  border: none;
  border-radius: 7px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  background: transparent;
  color: #7A6652;
  transition: all 0.2s;
}
.tab-btn:hover { color: #5C3A21; }
.tab-btn--active {
  background: #fff;
  color: #5C3A21;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(92,58,33,0.12);
}

/* 表单标题 */
.form-title {
  font-size: 22px;
  font-weight: 800;
  color: #2C1A0E;
  margin-bottom: 4px;
}
.form-sub {
  font-size: 13px;
  color: #7A6652;
  margin-bottom: 24px;
}

.auth-form :deep(.el-form-item__label) {
  color: #5C3A21;
  font-weight: 600;
  font-size: 13px;
  padding-bottom: 4px;
}
.auth-form :deep(.el-input__wrapper) {
  background: #F8F4EC;
  border-radius: 8px !important;
}
.auth-form :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #8C2F2F !important;
}
.auth-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px rgba(140,47,47,0.2) !important;
}
.auth-form :deep(.el-form-item) { margin-bottom: 16px; }

.submit-btn {
  width: 100%;
  height: 46px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 6px;
  border-radius: 10px !important;
  margin-top: 8px;
  background: linear-gradient(135deg, #7A5230, #5C3A21) !important;
  border: none !important;
  box-shadow: 0 4px 16px rgba(92,58,33,0.3);
  transition: all 0.2s !important;
}
.submit-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(92,58,33,0.4) !important;
}

.switch-tip {
  text-align: center;
  font-size: 13px;
  color: #7A6652;
  margin-top: 16px;
}
.switch-link {
  color: #8C2F2F;
  cursor: pointer;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.fade-slide-enter-active, .fade-slide-leave-active { transition: all 0.2s ease; }
.fade-slide-enter-from { opacity: 0; transform: translateX(12px); }
.fade-slide-leave-to   { opacity: 0; transform: translateX(-12px); }
</style>
