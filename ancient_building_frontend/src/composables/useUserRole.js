// composables/useUserRole.js —— 读取当前用户角色
import { computed } from 'vue'

export function useUserRole() {
  const userInfo = computed(() => {
    const raw = localStorage.getItem('userInfo')
    return raw ? JSON.parse(raw) : null
  })
  const isAdmin = computed(() => userInfo.value?.role === 'admin')
  return { userInfo, isAdmin }
}
