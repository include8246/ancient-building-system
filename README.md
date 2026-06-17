
# 🏯 古建筑健康监测与修缮管理系统

> 毕业论文：《古建筑数字化保护与管理系统》 | 计科B222-魏东

基于 **Django + Vue 3** 的古建筑数字化保护平台，围绕"**建筑 → 构件 → 病害 → 修缮**"核心数据链路，实现古建筑信息管理、病害监测、修缮追踪及三维模型可视化。

---

## ✨ 功能概览

| 模块 | 功能 |
|------|------|
| 📊 **仪表盘** | 建筑/构件/病害/修缮统计数据，ECharts 可视化图表，重点关注构件风险榜单 |
| 🏠 **建筑管理** | 古建筑基础信息 CRUD，按名称/年代/类型筛选 |
| 🧱 **构件管理** | 构件编码、类型、材质、尺寸、空间坐标管理，三维模型路径关联 |
| 🔍 **病害监测** | 病害类型分类（开裂/腐朽/虫蛀等10种），严重程度评估，照片记录 |
| 🔧 **修缮追踪** | 修缮方式管理（加固/替换/彩绘修复等10种），关联病害与操作人，历史追溯 |
| 🗺️ **三维可视化** | Three.js 加载 GLB 模型，点击构件高亮选中，与业务数据联动 |
| 👤 **用户权限** | 管理员/普通用户角色，Session 认证，页面级 & 按钮级权限控制 |

---

## 🛠️ 技术栈

| 层 | 技术 |
|----|------|
| 后端框架 | Django 4.2 |
| 数据库 | MySQL 8.0 |
| 前端框架 | Vue 3 + Vite |
| UI 组件库 | Element Plus |
| 可视化 | ECharts 5 |
| 三维引擎 | Three.js |
| HTTP 客户端 | Axios |

---

## 📐 系统架构

```
┌─────────────────────────────────────────────┐
│              浏览器 (Vue 3 + Vite)           │
│   Element Plus │ ECharts │ Three.js │ Axios │
└──────────────────┬──────────────────────────┘
                   │ REST API (/api/*)
┌──────────────────▼──────────────────────────┐
│             Django 4.2 (WSGI)               │
│   Session 认证 │ 权限装饰器 │ 统一JSON响应    │
├─────────────────────────────────────────────┤
│  user  │ building │ component │ disease │ repair │
├─────────────────────────────────────────────┤
│               MySQL 8.0                      │
└─────────────────────────────────────────────┘

模型关系:
  Building 1 ── N Component 1 ── N Disease
                                    │
                              1 ── N Repair (可选关联)
                                    │
                              User (操作人，可选)
```

---

## 🚀 快速启动

### 环境要求

| 工具 | 版本 |
|------|------|
| Python | 3.12+ |
| Node.js | 18+ |
| MySQL | 5.7+ / 8.0+ |

### 1. 数据库

```sql
CREATE DATABASE ancient_building_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

配置环境变量（可选，覆盖默认值）：

```bash
export DB_NAME=ancient_building_db
export DB_USER=root
export DB_PASSWORD=your_password
export DB_HOST=127.0.0.1
export DB_PORT=3306
export DJANGO_SECRET_KEY=your-secret-key
```

### 2. 后端

```bash
cd ancient_building_system
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

### 3. 前端

```bash
cd ancient_building_frontend
npm install
npm run dev
```

### 4. 访问

打开 **http://localhost:5173**

### 5. 初始化演示数据（可选）

```bash
cd ancient_building_system
python manage.py seed_data
```

---

## 📁 项目结构

```
wd_bs_code/
├── README.md
├── .gitignore
├── .env.example                    # 环境变量模板
├── 启动文档.md                      # 本地启动详细说明
├── 项目文件说明.md                   # 答辩用项目文件说明
│
├── ancient_building_system/         # 后端 Django 工程
│   ├── manage.py
│   ├── requirements.txt
│   ├── ancient_building_system/     # Django 配置
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── utils.py                 # 统一响应 & 权限装饰器
│   │   └── wsgi.py
│   ├── apps/
│   │   ├── user/                    # 用户模块
│   │   ├── building/                # 古建筑模块
│   │   ├── component/               # 构件模块（核心）
│   │   ├── disease/                 # 病害记录模块
│   │   └── repair/                  # 修缮记录模块
│   └── docs/
│       └── schema.sql               # 数据库建表 SQL
│
├── ancient_building_frontend/       # 前端 Vue 3 工程
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── api/index.js             # Axios 接口封装
│       ├── router/index.js          # 路由 & 守卫
│       ├── composables/             # 组合式函数
│       ├── components/              # 公共组件 (Layout, ModelViewer)
│       └── views/                   # 页面
│           ├── Dashboard.vue        # 仪表盘
│           ├── Building.vue         # 建筑管理
│           ├── Component.vue        # 构件管理
│           ├── Disease.vue          # 病害管理
│           ├── Repair.vue           # 修缮管理
│           ├── Model3D.vue          # 三维可视化
│           ├── Login.vue            # 登录注册
│           └── UserManage.vue       # 用户管理（管理员）
│
├── glb_tools/                       # GLB 模型构件名称提取工具
│   ├── extract_glb_component_names.py
│   └── output/
│
└── model/                           # 三维模型资源
    ├── 五间歇山周围廊.glb
    └── 九间庑殿周围廊.glb
```

---

## 📄 论文关键词

**古建筑保护；数字化管理；病害监测；修缮管理；Django**

---

## 📝 License

本项目为本科毕业设计作品，仅供学习交流使用。

---

> 🔗 [GitHub 仓库](https://github.com/include8246/ancient-building-system)
