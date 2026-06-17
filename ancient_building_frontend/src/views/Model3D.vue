<template>
  <div class="model3d-page">
    <aside class="side-panel">
      <div class="page-title panel-page-title">三维可视化</div>

      <div class="panel-section panel-section--compact">
        <div class="panel-title">建筑选择</div>
        <el-select
          v-model="selectedBuildingId"
          placeholder="请选择建筑"
          style="width: 100%"
          filterable
          @change="onBuildingChange"
        >
          <el-option
            v-for="building in buildingList"
            :key="building.id"
            :label="building.name"
            :value="building.id"
          >
            <div class="building-option">
              <span>{{ building.name }}</span>
              <el-tag size="small" type="warning" effect="plain">{{ building.era || '未知年代' }}</el-tag>
            </div>
          </el-option>
        </el-select>

        <div v-if="currentBuilding" class="building-overview">
          <div class="overview-main">
            <div>
              <div class="overview-name">{{ currentBuilding.name }}</div>
              <div class="overview-sub">{{ currentBuilding.type || '古建筑' }}</div>
            </div>
            <el-tag type="danger" effect="dark">{{ currentBuilding.era || '年代待补充' }}</el-tag>
          </div>
          <div class="overview-grid">
            <div>
              <span>构件数量</span>
              <strong>{{ componentList.length }}</strong>
            </div>
            <div>
              <span>类型数量</span>
              <strong>{{ componentTypes.length }}</strong>
            </div>
            <div class="overview-address">
              <span>建筑地址</span>
              <strong>{{ currentBuilding.address || '暂无' }}</strong>
            </div>
          </div>
        </div>
      </div>

      <div class="panel-section panel-section--compact">
        <div class="panel-title panel-title--between"><span>&#x6A21;&#x578B;&#x9009;&#x62E9;</span><span class="count-badge">{{ availableModels.length }}</span></div>
        <el-select
          v-model="selectedModelUrl"
          placeholder="&#x8BF7;&#x9009;&#x62E9;&#x6A21;&#x578B;"
          style="width: 100%"
          filterable
          @change="onModelChange"
        >
          <el-option
            v-for="model in availableModels"
            :key="model.url"
            :label="model.label"
            :value="model.url"
          >
            <div class="building-option">
              <span>{{ model.label }}</span>
              <el-tag size="small" effect="plain">.glb</el-tag>
            </div>
          </el-option>
        </el-select>
        <div class="tip-card" style="margin-top: 12px">
          <div class="tip-title">&#x4F7F;&#x7528;&#x8BF4;&#x660E;</div>
          <div>&#x5C06;&#x65B0;&#x7684; .glb &#x6587;&#x4EF6;&#x653E;&#x5165;&#x9879;&#x76EE;&#x6839;&#x76EE;&#x5F55;&#x7684; model &#x6587;&#x4EF6;&#x5939;&#x540E;&#xFF0C;&#x5237;&#x65B0;&#x672C;&#x9875;&#x5373;&#x53EF;&#x5728;&#x8FD9;&#x91CC;&#x9009;&#x62E9;&#x5C55;&#x793A;&#x3002;</div>
        </div>
      </div>

      <div class="panel-section panel-section--compact">
        <div class="panel-title">&#x6A21;&#x578B;&#x63A7;&#x5236;</div>
        <div class="control-grid">
          <el-button @click="viewerRef?.resetCamera()">
            <el-icon><Refresh /></el-icon>
            重置视角
          </el-button>
          <el-button @click="viewerRef?.toggleAutoRotate()">
            <el-icon><VideoPlay /></el-icon>
            自动旋转
          </el-button>
          <el-button @click="viewerRef?.toggleWireframe()">
            <el-icon><Grid /></el-icon>
            线框模式
          </el-button>
          <el-button @click="viewerRef?.toggleAxes()">
            <el-icon><Aim /></el-icon>
            坐标轴
          </el-button>
        </div>
        <div class="tip-card">
          <div class="tip-title">操作提示</div>
          <div>左键旋转，右键平移，滚轮缩放，点击模型可联动选中构件。</div>
        </div>
      </div>

    </aside>

    <section class="viewer-section">
      <div class="viewer-topbar">
        <div>
          <div class="page-title viewer-title">三维展示场景</div>
          <div class="viewer-subtitle">
            聚焦建筑模型、构件信息与空间结构，提升浏览沉浸感与信息可读性。
          </div>
        </div>
        <div class="viewer-meta">
          <span class="meta-chip">
            <el-icon><Box /></el-icon>
            {{ modelLoadInfo }}
          </span>
          <span class="meta-chip">
            <el-icon><DataAnalysis /></el-icon>
            {{ componentList.length }} 个构件
          </span>
        </div>
      </div>

      <div class="stats-row">
        <div class="stat-card">
          <span>木构件</span>
          <strong>{{ materialStats.wood }}</strong>
        </div>
        <div class="stat-card">
          <span>石构件</span>
          <strong>{{ materialStats.stone }}</strong>
        </div>
        <div class="stat-card">
          <span>屋面构件</span>
          <strong>{{ roofCount }}</strong>
        </div>
        <div class="stat-card stat-card--accent">
          <span>当前选中</span>
          <strong>{{ selectedComp?.name || '未选择' }}</strong>
        </div>
      </div>

      <div class="viewer-shell" v-loading="compLoading">
        <ModelViewer
          ref="viewerRef"
          :model-path="activeModelPath"
          :components="componentList"
          :selected-component="selectedComp"
          :show-axes="true"
          @select="onMeshSelect"
        />

        <transition name="fade-slide">
          <div v-if="selectedComp" class="floating-info-card">
            <div class="floating-info-card__header">
              <div>
                <div class="floating-info-card__title">{{ selectedComp.name || '未命名构件' }}</div>
                <div class="floating-info-card__code">{{ selectedComp.code || '暂无编码' }}</div>
              </div>
              <el-button text circle @click="selectedComp = null">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>

            <div class="floating-info-grid">
              <div>
                <span>类型</span>
                <strong>{{ selectedComp.type || '暂无' }}</strong>
              </div>
              <div>
                <span>材质</span>
                <strong>{{ selectedComp.material || '暂无' }}</strong>
              </div>
              <div>
                <span>坐标</span>
                <strong>{{ selectedComp.coord_xyz || '暂无' }}</strong>
              </div>
              <div>
                <span>尺寸</span>
                <strong>{{ selectedComp.size_info || '暂无' }}</strong>
              </div>
            </div>

            <div class="floating-actions">
              <el-button size="small" type="primary" @click="goToDiseaseRecord">
                <el-icon><Warning /></el-icon>
                病害记录
              </el-button>
              <el-button size="small" @click="goToRepairRecord">
                <el-icon><Tools /></el-icon>
                修缮记录
              </el-button>
            </div>
          </div>
        </transition>
      </div>
    </section>

    <aside class="component-panel">
      <div class="panel-section panel-section--list component-panel__section">
        <div class="panel-title panel-title--between">
          <span>构件列表</span>
          <span class="count-badge">{{ filteredComponents.length }}</span>
        </div>

        <el-input
          v-model="keyword"
          placeholder="搜索构件名称 / 编码"
          clearable
          class="search-input"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <div class="type-filter">
          <el-tag
            :effect="typeFilter === '' ? 'dark' : 'plain'"
            class="filter-tag"
            @click="typeFilter = ''"
          >全部</el-tag>
          <el-tag
            v-for="type in componentTypes"
            :key="type"
            :effect="typeFilter === type ? 'dark' : 'plain'"
            class="filter-tag"
            @click="typeFilter = type"
          >
            {{ type }}
          </el-tag>
        </div>

        <el-scrollbar class="component-scroll">
          <el-empty v-if="!filteredComponents.length" description="暂无构件数据" :image-size="64" />
          <div
            v-for="component in filteredComponents"
            :key="component.id"
            class="component-item"
            :class="{ 'component-item--active': selectedComp?.id === component.id }"
            @click="selectComponent(component)"
          >
            <div class="component-item__top">
              <el-tag size="small" :type="compTypeColor(component.type)" effect="plain">
                {{ component.type || '未分类' }}
              </el-tag>
              <span class="component-code">{{ component.code || '--' }}</span>
            </div>
            <div class="component-name">{{ component.name || '未命名构件' }}</div>
            <div class="component-meta">
              <span>{{ component.material || '材质待补充' }}</span>
              <span v-if="component.coord_xyz">{{ component.coord_xyz }}</span>
            </div>
          </div>
        </el-scrollbar>
      </div>
    </aside>

  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Aim,
  Box,
  Close,
  DataAnalysis,
  Grid,
  Refresh,
  Search,
  Tools,
  VideoPlay,
  Warning,
} from '@element-plus/icons-vue'
import ModelViewer from '../components/ModelViewer.vue'
import { buildingApi, componentApi } from '../api/index.js'

const router = useRouter()
const viewerRef = ref(null)
const compLoading = ref(false)

const defaultModelName = '\u4e94\u95f4\u6b47\u5c71\u5468\u56f4\u5eca.glb'

const buildingList = ref([])
const availableModels = ref([])
const componentList = ref([])
const selectedBuildingId = ref(null)
const selectedModelUrl = ref('')
const selectedComp = ref(null)
const typeFilter = ref('')
const keyword = ref('')
const activeModelPath = ref(`/api/building/models/${encodeURIComponent(defaultModelName)}`)
const modelLoadInfo = ref(defaultModelName)

const currentBuilding = computed(
  () => buildingList.value.find((building) => building.id === selectedBuildingId.value) || null,
)

const componentTypes = computed(() => {
  const types = componentList.value.map((item) => item.type).filter(Boolean)
  return [...new Set(types)]
})

const filteredComponents = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return componentList.value.filter((component) => {
    const matchType = !typeFilter.value || component.type === typeFilter.value
    if (!matchType) return false
    if (!kw) return true
    return [component.name, component.code, component.material]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(kw))
  })
})

const materialStats = computed(() => {
  const materials = componentList.value.map((item) => String(item.material || ''))
  return {
    wood: materials.filter((item) => item.includes('\u6728')).length,
    stone: materials.filter((item) => item.includes('\u77f3')).length,
  }
})

const roofCount = computed(
  () => componentList.value.filter((item) => String(item.type || '').includes('\u5c4b\u9762')).length,
)

const compTypeColorMap = {
  '\u67f1': '',
  '\u6881': 'success',
  '\u6597\u62f1': 'warning',
  '\u5c4b\u9762': 'info',
}
const compTypeColor = (type) => compTypeColorMap[type] || ''

function extractFileName(rawPath) {
  if (!rawPath) return ''
  const cleaned = String(rawPath).split('?')[0]
  const base = cleaned.split('/').filter(Boolean).pop() || ''
  try {
    return decodeURIComponent(base)
  } catch (_) {
    return base
  }
}

function getDefaultModelUrl() {
  return availableModels.value.find((item) => item.name === defaultModelName)?.url
    || availableModels.value[0]?.url
    || `/api/building/models/${encodeURIComponent(defaultModelName)}`
}

function findModelByPath(rawPath) {
  const filename = extractFileName(rawPath)
  return availableModels.value.find((item) => item.name === filename) || null
}

function applySelectedModel(url) {
  const nextUrl = url || getDefaultModelUrl()
  selectedModelUrl.value = nextUrl
  activeModelPath.value = nextUrl
  const matched = availableModels.value.find((item) => item.url === nextUrl)
  modelLoadInfo.value = matched?.name || extractFileName(nextUrl) || defaultModelName
}

function resolvePreferredModelUrl(building, components = []) {
  const directMatch = findModelByPath(building?.model_path)
  if (directMatch) return directMatch.url

  const componentMatch = components
    .map((item) => findModelByPath(item.model_path))
    .find(Boolean)
  if (componentMatch) return componentMatch.url

  const namedMatch = availableModels.value.find(
    (item) => item.label === building?.name || item.name === `${building?.name}.glb`,
  )
  if (namedMatch) return namedMatch.url

  return getDefaultModelUrl()
}

async function loadModels() {
  try {
    const res = await buildingApi.models()
    availableModels.value = res.data || []
    applySelectedModel(selectedModelUrl.value || getDefaultModelUrl())
  } catch (error) {
    availableModels.value = []
    applySelectedModel(getDefaultModelUrl())
    ElMessage.warning('\u6a21\u578b\u5217\u8868\u52a0\u8f7d\u5931\u8d25\uff0c\u5df2\u4f7f\u7528\u9ed8\u8ba4\u6a21\u578b\u3002')
  }
}

async function loadBuildings() {
  try {
    const res = await buildingApi.list()
    buildingList.value = res.data || []

    if (buildingList.value.length) {
      selectedBuildingId.value = buildingList.value[0].id
      await loadComponents(buildingList.value[0].id)
    } else {
      componentList.value = []
      applySelectedModel(getDefaultModelUrl())
    }
  } catch (error) {
    ElMessage.warning('\u5efa\u7b51\u5217\u8868\u52a0\u8f7d\u5931\u8d25\uff0c\u5df2\u663e\u793a\u9ed8\u8ba4\u6a21\u578b\u3002')
    componentList.value = []
    applySelectedModel(getDefaultModelUrl())
  }
}

function onModelChange(url) {
  applySelectedModel(url)
}

async function onBuildingChange(id) {
  selectedComp.value = null
  typeFilter.value = ''
  keyword.value = ''
  await loadComponents(id)
}

async function loadComponents(buildingId) {
  compLoading.value = true
  try {
    const res = await componentApi.list({ building_id: buildingId })
    componentList.value = res.data || []

    const building = buildingList.value.find((item) => item.id === buildingId)
    applySelectedModel(resolvePreferredModelUrl(building, componentList.value))
  } catch (error) {
    componentList.value = []
    applySelectedModel(getDefaultModelUrl())
    ElMessage.warning('\u6784\u4ef6\u6570\u636e\u52a0\u8f7d\u5931\u8d25\uff0c\u5df2\u5207\u6362\u4e3a\u9ed8\u8ba4\u5c55\u793a\u6a21\u578b\u3002')
  } finally {
    compLoading.value = false
  }
}

async function selectComponent(component) {
  selectedComp.value = component
  await nextTick()
  viewerRef.value?.focusComponent(component)
}

function onMeshSelect(mesh, info) {
  const matched = componentList.value.find(
    (item) => item.id === info.id || item.code === info.code || item.name === info.name,
  )

  selectedComp.value = matched || {
    id: null,
    name: info.name,
    type: info.type,
    code: info.code,
    material: info.material || '\u6682\u65e0',
    coord_xyz: info.coord_xyz || '',
    size_info: info.size_info || '',
  }
}

function goToDiseaseRecord() {
  router.push({ path: '/disease', query: { component_id: selectedComp.value?.id } })
}

function goToRepairRecord() {
  router.push({ path: '/repair', query: { component_id: selectedComp.value?.id } })
}

onMounted(async () => {
  await loadModels()
  await loadBuildings()
})
</script>

<style scoped>
.model3d-page {
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr) 320px;
  gap: 18px;
  height: calc(100vh - 58px - 40px);
  min-height: 680px;
}
.side-panel,
.component-panel,
.viewer-section {
  min-height: 0;
}
.side-panel,
.component-panel {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px;
  border-radius: var(--radius-lg);
  border: 1px solid rgba(216, 202, 173, 0.72);
  background: linear-gradient(180deg, #fffdf9 0%, #faf4e8 100%);
  box-shadow: var(--shadow-card);
  overflow: hidden;
}
.component-panel__section {
  flex: 1;
  min-height: 0;
}
.panel-page-title,
.viewer-title {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}
.panel-section {
  border: 1px solid rgba(216, 202, 173, 0.7);
  background: rgba(255, 255, 255, 0.72);
  border-radius: var(--radius);
  padding: 14px;
}
.panel-section--compact {
  flex-shrink: 0;
}
.panel-section--list {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.panel-title {
  margin-bottom: 10px;
  font-size: 13px;
  font-weight: 700;
  color: var(--color-primary);
}
.panel-title--between {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.building-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.building-overview {
  margin-top: 12px;
  padding: 14px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(92, 58, 33, 0.94), rgba(140, 47, 47, 0.94));
  color: #fff7eb;
}
.overview-main {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}
.overview-name {
  font-size: 16px;
  font-weight: 700;
}
.overview-sub {
  margin-top: 4px;
  font-size: 12px;
  opacity: 0.8;
}
.overview-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
.overview-grid span,
.floating-info-grid span,
.stat-card span {
  display: block;
  font-size: 12px;
  color: inherit;
  opacity: 0.8;
}
.overview-grid strong,
.floating-info-grid strong {
  display: block;
  margin-top: 4px;
  font-size: 13px;
  line-height: 1.45;
  word-break: break-word;
}
.overview-address {
  grid-column: 1 / -1;
}
.control-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
.tip-card {
  margin-top: 12px;
  padding: 12px;
  border-radius: 10px;
  background: #f6efe3;
  color: var(--color-text-sub);
  line-height: 1.7;
}
.tip-title {
  margin-bottom: 6px;
  font-size: 12px;
  font-weight: 700;
  color: var(--color-primary);
}
.count-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 22px;
  height: 22px;
  padding: 0 8px;
  border-radius: 999px;
  background: var(--color-accent);
  color: #fff;
  font-size: 12px;
}
.search-input {
  margin-bottom: 12px;
}
.type-filter {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}
.filter-tag {
  cursor: pointer;
}
.component-scroll {
  flex: 1;
  min-height: 0;
}
.component-item {
  padding: 12px;
  border-radius: 12px;
  border: 1px solid transparent;
  background: #fbf6ec;
  transition: all var(--transition);
  cursor: pointer;
}
.component-item + .component-item {
  margin-top: 8px;
}
.component-item:hover {
  transform: translateY(-1px);
  border-color: rgba(140, 47, 47, 0.28);
  box-shadow: 0 10px 22px rgba(92, 58, 33, 0.12);
}
.component-item--active {
  border-color: rgba(140, 47, 47, 0.55);
  background: linear-gradient(135deg, #fff8ef 0%, #f8e7d8 100%);
  box-shadow: 0 12px 24px rgba(140, 47, 47, 0.16);
}
.component-item__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.component-code {
  font-family: Consolas, Monaco, monospace;
  font-size: 11px;
  color: var(--color-text-sub);
}
.component-name {
  margin: 8px 0 6px;
  font-size: 14px;
  font-weight: 700;
  color: var(--color-text);
}
.component-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: var(--color-text-sub);
}
.viewer-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-width: 0;
}
.viewer-topbar {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}
.viewer-subtitle {
  margin-top: 6px;
  color: var(--color-text-sub);
  line-height: 1.7;
}
.viewer-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: flex-end;
}
.meta-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 12px;
  border-radius: 999px;
  border: 1px solid rgba(216, 202, 173, 0.8);
  background: rgba(255, 255, 255, 0.82);
  color: var(--color-primary);
}
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}
.stat-card {
  padding: 16px;
  border-radius: 14px;
  border: 1px solid rgba(216, 202, 173, 0.8);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.92), rgba(250, 244, 232, 0.92));
  box-shadow: var(--shadow-card);
}
.stat-card strong {
  display: block;
  margin-top: 8px;
  color: var(--color-primary);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.3;
  word-break: break-word;
}
.stat-card--accent {
  background: linear-gradient(135deg, rgba(92, 58, 33, 0.95), rgba(140, 47, 47, 0.9));
}
.stat-card--accent span,
.stat-card--accent strong {
  color: #fff7eb;
}
.viewer-shell {
  position: relative;
  flex: 1;
  min-height: 0;
  overflow: hidden;
  border-radius: 20px;
  border: 1px solid rgba(216, 202, 173, 0.78);
  background: linear-gradient(180deg, #fcfaf5 0%, #f1e7d7 100%);
  box-shadow: 0 24px 50px rgba(92, 58, 33, 0.16);
}
.floating-info-card {
  position: absolute;
  top: 18px;
  right: 18px;
  width: min(360px, calc(100% - 36px));
  padding: 16px;
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  background: rgba(39, 23, 13, 0.78);
  color: #fff7eb;
  backdrop-filter: blur(10px);
  box-shadow: 0 18px 42px rgba(0, 0, 0, 0.28);
}
.floating-info-card__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}
.floating-info-card__title {
  font-size: 16px;
  font-weight: 700;
}
.floating-info-card__code {
  margin-top: 4px;
  font-family: Consolas, Monaco, monospace;
  font-size: 12px;
  color: rgba(255, 247, 235, 0.72);
}
.floating-info-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
.floating-actions {
  display: flex;
  gap: 10px;
  margin-top: 16px;
}
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.24s ease;
}
.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
@media (max-width: 1440px) {
  .stats-row {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@media (max-width: 1180px) {
  .model3d-page {
    grid-template-columns: 1fr;
    height: auto;
  }
  .side-panel,
  .component-panel {
    max-height: none;
  }
  .viewer-shell {
    min-height: 640px;
  }
}
@media (max-width: 768px) {
  .side-panel,
  .component-panel,
  .viewer-section {
    gap: 12px;
  }
  .viewer-topbar,
  .floating-actions {
    flex-direction: column;
  }
  .viewer-meta {
    justify-content: flex-start;
  }
  .stats-row,
  .overview-grid,
  .control-grid,
  .floating-info-grid {
    grid-template-columns: 1fr;
  }
  .floating-info-card {
    left: 12px;
    right: 12px;
    top: auto;
    bottom: 12px;
    width: auto;
  }
}
</style>
