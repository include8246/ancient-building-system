// main.js —— 应用入口，注册全局依赖
import { createApp } from 'vue'
import App from './App.vue'
import router from './router/index.js'

// Element Plus 完整引入
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'

// Element Plus 图标
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

// 全局样式（设计变量 + 基础重置）
import './style.css'

const app = createApp(App)

// 注册所有图标为全局组件
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(ElementPlus, { locale: zhCn })
app.use(router)
app.mount('#app')
