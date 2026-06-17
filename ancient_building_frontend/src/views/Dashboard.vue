<template>
  <div class="dashboard">
    <div class="welcome-banner">
      <div class="welcome-left">
        <div class="welcome-greeting">{{ text.welcomePrefix }}<span class="name">{{ userInfo?.username }}</span></div>
        <div class="welcome-sub">{{ text.welcomeSub }}</div>
      </div>
      <div class="welcome-right">
        <div class="date-badge">
          <el-icon><Calendar /></el-icon>
          {{ today }}
        </div>
      </div>
    </div>

    <div class="stat-grid">
      <div
        v-for="card in statCards"
        :key="card.label"
        class="stat-card"
        :style="{ '--accent': card.color, '--accent-light': card.colorLight }"
      >
        <div class="stat-icon-wrap">
          <el-icon :size="24"><component :is="card.icon" /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-num">
            <span class="num-value">{{ card.value ?? '--' }}</span>
            <span class="num-unit">{{ card.unit }}</span>
          </div>
          <div class="stat-label">{{ card.label }}</div>
        </div>
        <div class="stat-trend" v-if="card.value !== null">
          <span class="trend-dot"></span>
          <span class="trend-text">{{ card.hint }}</span>
        </div>
      </div>
    </div>

    <div class="overview-grid">
      <div class="page-card score-card">
        <div class="page-title">{{ text.protectionOverview }}</div>
        <div class="score-layout">
          <div class="score-ring" :style="{ '--score': `${riskScore}%` }">
            <div class="score-value">{{ riskScore }}</div>
            <div class="score-label">{{ text.compositeIndex }}</div>
          </div>
          <div class="score-detail">
            <div class="score-item">
              <span>{{ text.criticalDisease }}</span>
              <strong>{{ criticalDiseaseCount }}</strong>
            </div>
            <div class="score-item">
              <span>{{ text.repairRecorded }}</span>
              <strong>{{ repairTotal }}</strong>
            </div>
            <div class="score-item">
              <span>{{ text.componentCoverage }}</span>
              <strong>{{ diseaseCoverage }}%</strong>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="chart-grid">
      <div class="page-card chart-wrap">
        <div class="page-title">{{ text.componentDistribution }}</div>
        <div ref="barChartRef" class="chart-box"></div>
      </div>
      <div class="page-card chart-wrap">
        <div class="page-title">{{ text.diseaseTypeDistribution }}</div>
        <div ref="pieChartRef" class="chart-box"></div>
      </div>
      <div class="page-card chart-wrap">
        <div class="page-title">{{ text.severityDistribution }}</div>
        <div ref="severityChartRef" class="chart-box"></div>
      </div>
      <div class="page-card chart-wrap">
        <div class="page-title">{{ text.weeklyRepairTrend }}</div>
        <div ref="repairChartRef" class="chart-box"></div>
      </div>
    </div>

    <div class="page-card risk-card bottom-risk-card">
      <div class="page-title">
        {{ text.focusComponents }}
        <span class="title-note">{{ text.riskAutoSort }}</span>
      </div>
      <div class="risk-list">
        <div
          v-for="(item, index) in topRiskComponents"
          :key="item.name"
          class="risk-item"
          :class="`risk-${item.level}`"
        >
          <div class="rank-badge">{{ index + 1 }}</div>
          <div class="risk-content">
            <div class="risk-head">
              <div class="risk-title-group">
                <span class="risk-name">{{ item.name }}</span>
                <span class="risk-sub">
                  {{ item.code || text.noCode }} ? {{ text.diseaseShort }} {{ item.count }} ? {{ text.criticalShort }} {{ item.criticalCount }} ? {{ text.repairShort }} {{ item.repairCount }}
                </span>
              </div>
              <span class="risk-level">{{ item.levelText }}</span>
            </div>
            <div class="risk-bar">
              <span :style="{ width: `${item.percent}%` }"></span>
            </div>
          </div>
        </div>
        <div v-if="!topRiskComponents.length" class="empty-tip">{{ text.noDiseaseData }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { buildingApi, componentApi, diseaseApi, repairApi } from '../api/index.js'

// 页面固定文案。这里使用 Unicode 转义，避免不同编辑器/终端编码导致中文乱码。
const text = {
  welcomePrefix: '\u6b22\u8fce\u56de\u6765\uff0c',
  welcomeSub: '\u53e4\u5efa\u7b51\u5e94\u6025\u7ba1\u7406\u4fdd\u62a4 \u00b7 \u6784\u4ef6\u7ea7\u4fe1\u606f\u7ba1\u7406\u7cfb\u7edf',
  protectionOverview: '\u4fdd\u62a4\u72b6\u6001\u6982\u89c8',
  compositeIndex: '\u7efc\u5408\u6307\u6570',
  criticalDisease: '\u4e25\u91cd/\u5371\u9669\u75c5\u5bb3',
  repairRecorded: '\u5df2\u8bb0\u5f55\u4fee\u7f2e',
  componentCoverage: '\u6d89\u53ca\u6784\u4ef6\u6bd4\u4f8b',
  componentDistribution: '\u5404\u5efa\u7b51\u6784\u4ef6\u6570\u91cf\u5206\u5e03',
  diseaseTypeDistribution: '\u75c5\u5bb3\u7c7b\u578b\u5206\u5e03',
  severityDistribution: '\u75c5\u5bb3\u4e25\u91cd\u7a0b\u5ea6',
  weeklyRepairTrend: '\u4fee\u7f2e\u8bb0\u5f55\u6bcf\u5468\u8d8b\u52bf',
  focusComponents: '\u91cd\u70b9\u5173\u6ce8\u6784\u4ef6',
  riskAutoSort: '\u6309\u75c5\u5bb3\u98ce\u9669\u81ea\u52a8\u6392\u5e8f',
  noCode: '\u65e0\u7f16\u7801',
  diseaseShort: '\u75c5\u5bb3',
  criticalShort: '\u4e25\u91cd',
  repairShort: '\u4fee\u7f2e',
  noDiseaseData: '\u6682\u65e0\u75c5\u5bb3\u6570\u636e',
}

// 统计卡片、风险等级和病害等级等业务标签，统一放在一起便于维护。
const labels = {
  buildingTotal: '\u53e4\u5efa\u7b51\u603b\u6570',
  componentTotal: '\u6784\u4ef6\u603b\u6570',
  diseaseTotal: '\u75c5\u5bb3\u8bb0\u5f55\u6570',
  repairTotal: '\u4fee\u7f2e\u8bb0\u5f55\u6570',
  criticalTotal: '\u4e25\u91cd\u75c5\u5bb3',
  modelTotal: '\u6a21\u578b\u8d44\u6e90',
  basicArchive: '\u57fa\u7840\u6863\u6848',
  componentStorage: '\u6784\u4ef6\u5165\u5e93',
  inspectionRecord: '\u5de1\u68c0\u8bb0\u5f55',
  closedLoop: '\u6cbb\u7406\u95ed\u73af',
  priority: '\u4f18\u5148\u5904\u7406',
  asset3d: '\u4e09\u7ef4\u8d44\u4ea7',
  place: '\u5904',
  piece: '\u4ef6',
  record: '\u6761',
  item: '\u4e2a',
  light: '\u8f7b\u5fae',
  normal: '\u4e00\u822c',
  serious: '\u4e25\u91cd',
  danger: '\u5371\u9669',
  highRisk: '\u9ad8\u98ce\u9669',
  needFocus: '\u9700\u5173\u6ce8',
  watch: '\u89c2\u5bdf',
  noDate: '\u672a\u586b\u5199\u65e5\u671f',
  empty: '\u672a\u586b\u5199',
}

const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
const today = new Date().toLocaleDateString('zh-CN', {
  year: 'numeric',
  month: 'long',
  day: 'numeric',
  weekday: 'long',
})

// 首页顶部的 6 张统计卡片，数值在 loadStats 中通过接口返回后填充。
const statCards = reactive([
  { label: labels.buildingTotal, value: null, unit: labels.place, icon: 'OfficeBuilding', hint: labels.basicArchive, color: '#5C3A21', colorLight: 'rgba(92,58,33,0.1)' },
  { label: labels.componentTotal, value: null, unit: labels.piece, icon: 'Grid', hint: labels.componentStorage, color: '#2F6F6A', colorLight: 'rgba(47,111,106,0.1)' },
  { label: labels.diseaseTotal, value: null, unit: labels.record, icon: 'Warning', hint: labels.inspectionRecord, color: '#8C2F2F', colorLight: 'rgba(140,47,47,0.1)' },
  { label: labels.repairTotal, value: null, unit: labels.record, icon: 'Tools', hint: labels.closedLoop, color: '#B07040', colorLight: 'rgba(176,112,64,0.12)' },
  { label: labels.criticalTotal, value: null, unit: labels.record, icon: 'TrendCharts', hint: labels.priority, color: '#C04F3A', colorLight: 'rgba(192,79,58,0.12)' },
  { label: labels.modelTotal, value: null, unit: labels.item, icon: 'Files', hint: labels.asset3d, color: '#3E5F8A', colorLight: 'rgba(62,95,138,0.12)' },
])

const barChartRef = ref(null)
const pieChartRef = ref(null)
const severityChartRef = ref(null)
const repairChartRef = ref(null)
const componentTotal = ref(0)
const repairTotal = ref(0)
const diseasesData = ref([])
const topRiskComponents = ref([])

let barChart = null
let pieChart = null
let severityChart = null
let repairChart = null

// 严重/危险病害数量，用于统计卡片和保护状态指数计算。
const criticalDiseaseCount = computed(() => diseasesData.value.filter(d => [labels.serious, labels.danger].includes(d.severity)).length)

// 病害覆盖比例：有病害记录的构件数 / 构件总数。
const diseaseCoverage = computed(() => {
  if (!componentTotal.value) return 0
  const ids = new Set(diseasesData.value.map(d => d.component_id).filter(Boolean))
  return Math.round((ids.size / componentTotal.value) * 100)
})

// 综合保护指数：病害覆盖和严重病害会扣分，已有修缮记录会加分。
// 该指数是首页展示用的动态指标，不直接存入数据库。
const riskScore = computed(() => {
  const coveragePenalty = Math.min(diseaseCoverage.value, 45)
  const criticalPenalty = Math.min(criticalDiseaseCount.value * 5, 35)
  const repairBonus = Math.min(repairTotal.value * 2, 20)
  return Math.max(0, Math.min(100, 100 - coveragePenalty - criticalPenalty + repairBonus))
})

// 首页数据总入口：并行请求建筑、构件、病害、修缮和模型资源，再分发给各个图表。
async function loadStats() {
  try {
    const [bRes, cRes, dRes, rRes, mRes] = await Promise.all([
      buildingApi.list(),
      componentApi.list(),
      diseaseApi.list(),
      repairApi.list(),
      buildingApi.models(),
    ])

    const buildings = bRes.data || []
    const components = cRes.data || []
    const diseases = dRes.data || []
    const repairs = rRes.data || []

    statCards[0].value = buildings.length
    statCards[1].value = components.length
    statCards[2].value = diseases.length
    statCards[3].value = repairs.length
    statCards[4].value = diseases.filter(d => [labels.serious, labels.danger].includes(d.severity)).length
    statCards[5].value = mRes.data?.length ?? 0

    componentTotal.value = components.length
    repairTotal.value = repairs.length
    diseasesData.value = diseases

    // 建筑-构件柱状图：按建筑 id 统计每个建筑包含的构件数量。
    renderBarChart(
      buildings.map(b => b.name),
      buildings.map(b => components.filter(c => c.building_id === b.id).length)
    )

    // 病害类型、严重程度和修缮趋势均由已有接口数据在前端聚合生成。
    renderPieChart(toChartData(countBy(diseases, 'type')))
    renderSeverityChart(toChartData(countBy(diseases, 'severity'), [labels.light, labels.normal, labels.serious, labels.danger]))
    renderRepairChart(buildWeeklyRepairData(repairs))
    topRiskComponents.value = buildTopRiskComponents(diseases, repairs)
  } catch (_) {}
}

// 通用分组计数工具：把数组按照某个字段统计成 { 字段值: 数量 }。
function countBy(rows, key) {
  return rows.reduce((map, row) => {
    const value = row[key] || labels.empty
    map[value] = (map[value] || 0) + 1
    return map
  }, {})
}

// 将对象形式的统计结果转换成 ECharts 需要的 [{ name, value }]。
// 如果传入 order，则按指定顺序输出，适合“轻微/一般/严重/危险”这类固定枚举。
function toChartData(map, order = null) {
  const entries = order
    ? order.map(name => [name, map[name] || 0])
    : Object.entries(map).sort((a, b) => b[1] - a[1])
  return entries.map(([name, value]) => ({ name, value }))
}

// 生成底部“重点关注构件”榜单。
// 排序依据综合考虑病害数量、病害严重程度、严重/危险病害数量和修缮跟进情况。
function buildTopRiskComponents(diseases, repairs) {
  const map = {}
  const severityWeight = { [labels.light]: 1, [labels.normal]: 2, [labels.serious]: 4, [labels.danger]: 5 }

  // 先统计每个构件已有多少条修缮记录，后续用于判断是否已被跟进。
  const repairMap = repairs.reduce((acc, item) => {
    if (!item.component_id) return acc
    acc[item.component_id] = (acc[item.component_id] || 0) + 1
    return acc
  }, {})

  // 按构件聚合病害，累计普通数量、严重数量和加权风险分。
  diseases.forEach(d => {
    const key = d.component_id || d.component_name
    if (!map[key]) {
      map[key] = {
        id: d.component_id,
        name: d.component_name || '\u672a\u77e5\u6784\u4ef6',
        code: d.component_code,
        count: 0,
        criticalCount: 0,
        weightedScore: 0,
        latestDate: '',
      }
    }
    map[key].count += 1
    map[key].weightedScore += severityWeight[d.severity] || 1
    if ([labels.serious, labels.danger].includes(d.severity)) map[key].criticalCount += 1
    if (d.check_date && (!map[key].latestDate || d.check_date > map[key].latestDate)) {
      map[key].latestDate = d.check_date
    }
  })

  // 风险等级只用于前端展示：高风险、需关注、观察。
  const list = Object.values(map)
    .map(item => {
      const repairCount = repairMap[item.id] || 0
      const score = item.weightedScore + item.criticalCount * 2 - Math.min(repairCount, 3)
      const level = item.criticalCount >= 2 ? 'high' : item.criticalCount >= 1 || item.count >= 3 ? 'medium' : 'low'
      return {
        ...item,
        score,
        repairCount,
        level,
        latestDate: item.latestDate || labels.noDate,
        levelText: { high: labels.highRisk, medium: labels.needFocus, low: labels.watch }[level],
      }
    })
    .sort((a, b) => b.score - a.score)
    .slice(0, 5)

  const max = Math.max(...list.map(item => item.score), 1)
  return list.map(item => ({ ...item, percent: Math.max(10, Math.round((item.score / max) * 100)) }))
}

// 将修缮记录按“周”聚合。横轴使用每周周一日期，便于观察近期修缮趋势。
function buildWeeklyRepairData(repairs) {
  const map = {}
  repairs.forEach(item => {
    const week = getWeekLabel(item.date)
    map[week] = (map[week] || 0) + 1
  })
  return Object.entries(map)
    .sort(([a], [b]) => a.localeCompare(b))
    .slice(-8)
    .map(([name, value]) => ({ name, value }))
}

// 根据任意日期计算其所在周的周一，返回 YYYY-MM-DD。
function getWeekLabel(rawDate) {
  if (!rawDate) return labels.empty
  const date = new Date(rawDate)
  if (Number.isNaN(date.getTime())) return labels.empty
  const day = date.getDay() || 7
  const monday = new Date(date)
  monday.setDate(date.getDate() - day + 1)
  const year = monday.getFullYear()
  const month = String(monday.getMonth() + 1).padStart(2, '0')
  const dayOfMonth = String(monday.getDate()).padStart(2, '0')
  return `${year}-${month}-${dayOfMonth}`
}

// 渲染“各建筑构件数量分布”柱状图。
function renderBarChart(names, values) {
  if (!barChartRef.value) return
  barChart?.dispose()
  barChart = echarts.init(barChartRef.value)
  barChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, borderRadius: 8 },
    grid: { left: 16, right: 16, bottom: 40, top: 20, containLabel: true },
    xAxis: {
      type: 'category',
      data: names,
      axisLabel: { color: '#7A6652', fontSize: 12, interval: 0, rotate: names.length > 5 ? 20 : 0 },
      axisLine: { lineStyle: { color: '#D8CAAD' } },
      axisTick: { show: false },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#7A6652' },
      splitLine: { lineStyle: { color: '#EDE4D3', type: 'dashed' } },
      axisLine: { show: false },
    },
    series: [{
      data: values,
      type: 'bar',
      barMaxWidth: 52,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#4C9A91' },
          { offset: 1, color: '#2F6F6A' },
        ]),
        borderRadius: [6, 6, 0, 0],
      },
    }],
  })
}

// 渲染“病害类型分布”环形图。
function renderPieChart(data) {
  if (!pieChartRef.value) return
  pieChart?.dispose()
  const colors = ['#8C2F2F', '#B07040', '#2F6F6A', '#3E5F8A', '#C89060', '#7A6652', '#D4A070', '#5C3A21']
  pieChart = echarts.init(pieChartRef.value)
  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)', borderRadius: 8 },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center',
      textStyle: { color: '#7A6652', fontSize: 12 },
      icon: 'circle',
    },
    series: [{
      type: 'pie',
      radius: ['42%', '68%'],
      center: ['38%', '50%'],
      avoidLabelOverlap: true,
      label: { show: false },
      labelLine: { show: false },
      data: data.map((d, i) => ({
        ...d,
        itemStyle: { color: colors[i % colors.length], borderRadius: 4 },
      })),
    }],
  })
}

// 渲染“病害严重程度”柱状图，颜色按风险等级区分。
function renderSeverityChart(data) {
  if (!severityChartRef.value) return
  severityChart?.dispose()
  severityChart = echarts.init(severityChartRef.value)
  severityChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, borderRadius: 8 },
    grid: { left: 16, right: 16, bottom: 28, top: 24, containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(item => item.name),
      axisTick: { show: false },
      axisLabel: { color: '#7A6652' },
      axisLine: { lineStyle: { color: '#D8CAAD' } },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#7A6652' },
      splitLine: { lineStyle: { color: '#EDE4D3', type: 'dashed' } },
    },
    series: [{
      type: 'bar',
      barWidth: 34,
      data: data.map(item => ({
        value: item.value,
        itemStyle: {
          color: {
            [labels.light]: '#6E91B5',
            [labels.normal]: '#B07040',
            [labels.serious]: '#C04F3A',
            [labels.danger]: '#8C2F2F',
          }[item.name] || '#7A6652',
          borderRadius: [6, 6, 0, 0],
        },
      })),
    }],
  })
}

// 渲染“修缮记录每周趋势”折线图。
function renderRepairChart(data) {
  if (!repairChartRef.value) return
  repairChart?.dispose()
  repairChart = echarts.init(repairChartRef.value)
  repairChart.setOption({
    tooltip: { trigger: 'axis', borderRadius: 8 },
    grid: { left: 16, right: 16, bottom: 30, top: 24, containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(item => item.name),
      boundaryGap: false,
      axisLabel: { color: '#7A6652' },
      axisLine: { lineStyle: { color: '#D8CAAD' } },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#7A6652' },
      splitLine: { lineStyle: { color: '#EDE4D3', type: 'dashed' } },
    },
    series: [{
      type: 'line',
      smooth: true,
      symbolSize: 8,
      data: data.map(item => item.value),
      lineStyle: { width: 3, color: '#3E5F8A' },
      itemStyle: { color: '#3E5F8A' },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(62,95,138,0.28)' },
          { offset: 1, color: 'rgba(62,95,138,0.02)' },
        ]),
      },
    }],
  })
}

// 窗口尺寸变化时同步调整全部 ECharts 实例，防止图表变形。
function handleResize() {
  barChart?.resize()
  pieChart?.resize()
  severityChart?.resize()
  repairChart?.resize()
}

// 页面挂载后拉取数据，并绑定窗口 resize 事件。
onMounted(() => {
  loadStats()
  window.addEventListener('resize', handleResize)
})

// 页面离开时清理图表实例和事件监听，避免重复进入页面后内存占用增加。
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  barChart?.dispose()
  pieChart?.dispose()
  severityChart?.dispose()
  repairChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.welcome-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, var(--color-primary) 0%, #3A2010 100%);
  border-radius: var(--radius-lg);
  padding: 22px 28px;
  color: #F5F0E6;
  box-shadow: 0 4px 20px rgba(92, 58, 33, 0.25);
  position: relative;
  overflow: hidden;
}

.welcome-banner::before {
  content: '';
  position: absolute;
  right: 36px;
  bottom: -46px;
  width: 260px;
  height: 180px;
  border: 1px solid rgba(245, 240, 230, 0.08);
  border-radius: 50%;
  transform: rotate(-12deg);
  pointer-events: none;
}

.welcome-greeting {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 6px;
}

.welcome-greeting .name { color: #F5D89A; }

.welcome-sub {
  font-size: 12px;
  color: rgba(245, 240, 230, 0.68);
}

.date-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 30px;
  padding: 8px 16px;
  font-size: 13px;
  color: rgba(245, 240, 230, 0.85);
  backdrop-filter: blur(4px);
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 16px;
}

.stat-card {
  background: var(--color-card);
  border: 1px solid rgba(216, 202, 173, 0.5);
  border-top: 3px solid var(--accent);
  border-radius: var(--radius-lg);
  padding: 22px 18px;
  display: flex;
  align-items: flex-start;
  gap: 14px;
  box-shadow: var(--shadow-card);
  position: relative;
  overflow: hidden;
  transition: box-shadow 0.2s, transform 0.2s;
}

.stat-card:hover {
  box-shadow: var(--shadow-hover);
  transform: translateY(-3px);
}

.stat-icon-wrap {
  width: 46px;
  height: 46px;
  border-radius: 12px;
  background: var(--accent-light);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--accent);
  flex-shrink: 0;
}

.stat-body { flex: 1; }

.stat-num {
  display: flex;
  align-items: baseline;
  gap: 4px;
  margin-bottom: 4px;
}

.num-value {
  font-size: 30px;
  font-weight: 800;
  color: var(--color-primary);
  line-height: 1;
}

.num-unit {
  font-size: 13px;
  color: var(--color-text-sub);
}

.stat-label {
  font-size: 13px;
  color: var(--color-text-sub);
}

.stat-trend {
  position: absolute;
  top: 14px;
  right: 14px;
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  color: var(--accent);
}

.trend-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--accent);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.overview-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}

.chart-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.score-card,
.chart-wrap {
  min-height: 300px;
}

.bottom-risk-card {
  min-height: 300px;
}

.chart-box {
  width: 100%;
  height: 230px;
}

.score-layout {
  display: grid;
  grid-template-columns: 180px 1fr;
  align-items: center;
  gap: 26px;
  min-height: 200px;
}

.score-ring {
  width: 168px;
  height: 168px;
  border-radius: 50%;
  background:
    radial-gradient(circle at center, var(--color-card) 58%, transparent 59%),
    conic-gradient(#2F6F6A 0 var(--score), #EDE4D3 var(--score) 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: inset 0 0 0 1px rgba(216, 202, 173, 0.4);
}

.score-value {
  font-size: 42px;
  line-height: 1;
  font-weight: 800;
  color: #2F6F6A;
}

.score-label {
  margin-top: 8px;
  font-size: 12px;
  color: var(--color-text-sub);
}

.score-detail {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.score-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 14px;
  border: 1px solid rgba(216, 202, 173, 0.55);
  border-radius: 8px;
  background: #FBF7EF;
}

.score-item span { color: var(--color-text-sub); }

.score-item strong {
  color: var(--color-primary);
  font-size: 18px;
}

.title-note {
  margin-left: auto;
  font-size: 12px;
  font-weight: 500;
  color: var(--color-text-sub);
}

.risk-list {
  display: flex;
  flex-direction: column;
  gap: 9px;
  min-height: 200px;
}

.risk-item {
  display: grid;
  grid-template-columns: 36px minmax(0, 1fr);
  align-items: center;
  gap: 10px;
  padding: 9px 10px;
  border: 1px solid rgba(216, 202, 173, 0.62);
  border-radius: 8px;
  background: linear-gradient(135deg, #FFFDF8 0%, #FBF7EF 100%);
  position: relative;
  overflow: hidden;
}

.risk-item::before {
  content: '';
  position: absolute;
  inset: 0 auto 0 0;
  width: 4px;
  background: var(--risk-color);
}

.risk-high {
  --risk-color: #8C2F2F;
  --risk-soft: #F7EAEA;
  --risk-grad: #D9A071;
}

.risk-medium {
  --risk-color: #B07040;
  --risk-soft: #FBF0E5;
  --risk-grad: #D4A070;
}

.risk-low {
  --risk-color: #2F6F6A;
  --risk-soft: #E8F3F1;
  --risk-grad: #76B5AC;
}

.rank-badge {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--risk-soft);
  color: var(--risk-color);
  font-weight: 800;
}

.risk-content {
  min-width: 0;
}

.risk-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.risk-title-group {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.risk-name {
  color: var(--color-text);
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.risk-sub {
  margin-top: 2px;
  color: var(--color-text-sub);
  font-size: 11px;
}

.risk-level {
  flex-shrink: 0;
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--risk-soft);
  color: var(--risk-color);
  font-size: 11px;
  font-weight: 700;
}

.risk-bar {
  height: 7px;
  margin-top: 7px;
  border-radius: 999px;
  background: #EDE4D3;
  overflow: hidden;
}

.risk-bar span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--risk-grad), var(--risk-color));
}

.empty-tip {
  min-height: 160px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-sub);
}

@media (max-width: 1400px) {
  .stat-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}

@media (max-width: 980px) {
  .stat-grid,
  .chart-grid {
    grid-template-columns: 1fr;
  }

  .score-layout {
    grid-template-columns: 1fr;
    justify-items: center;
  }
}

@media (max-width: 720px) {
  .welcome-banner {
    align-items: flex-start;
    flex-direction: column;
    gap: 14px;
  }

  .stat-card { padding: 18px; }
  .risk-item { grid-template-columns: 32px minmax(0, 1fr); }
  .risk-head { flex-direction: row; }
  .risk-level { align-self: flex-start; }
}
</style>
