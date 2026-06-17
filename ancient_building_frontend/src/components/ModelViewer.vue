<template>
  <div ref="containerRef" class="viewer-root">
    <canvas ref="canvasRef" class="viewer-canvas" />

    <transition name="fade">
      <div v-if="loadingState !== 'idle'" class="loading-mask">
        <div class="loading-inner">
          <div class="loading-spinner"></div>
          <div class="loading-text">
            {{ loadingState === 'loading' ? `模型加载中 ${loadProgress}%` : '模型加载失败，已切换为示意模型' }}
          </div>
        </div>
      </div>
    </transition>

    <div class="viewer-hud viewer-hud--top-left">
      <div class="hud-card">
        <div class="hud-title">场景导航</div>
        <div class="hud-text">点击构件高亮，滚轮缩放，按住右键平移模型。</div>
      </div>
    </div>

    <div class="viewer-hud viewer-hud--bottom-left">
      <div class="hud-pills">
        <span class="hud-pill">{{ meshList.length }} 个可交互网格</span>
        <span class="hud-pill">{{ autoRotateEnabled ? '自动旋转中' : '手动浏览' }}</span>
      </div>
    </div>

    <div class="viewer-toolbar">
      <button class="tool-btn" title="重置视角" @click="resetCamera">⌂</button>
      <button class="tool-btn" title="自动旋转" @click="toggleAutoRotate">↻</button>
      <button class="tool-btn" title="线框模式" @click="toggleWireframe">#</button>
      <button class="tool-btn" title="坐标轴" @click="toggleAxes">⊕</button>
      <button class="tool-btn" title="全屏" @click="toggleFullscreen">⛶</button>
    </div>

    <div v-if="hoverInfo" class="hover-tooltip" :style="hoverInfo.pos">
      {{ hoverInfo.label }}
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref, shallowRef, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

const props = defineProps({
  modelPath: { type: String, default: '' },
  components: { type: Array, default: () => [] },
  selectedComponent: { type: Object, default: null },
  showAxes: { type: Boolean, default: true },
})

const emit = defineEmits(['select'])

const containerRef = ref(null)
const canvasRef = ref(null)
const loadingState = ref('idle')
const loadProgress = ref(0)
const hoverInfo = ref(null)
const autoRotateEnabled = ref(false)

const scene = shallowRef(null)
const camera = shallowRef(null)
const renderer = shallowRef(null)
const controls = shallowRef(null)
const axesHelper = shallowRef(null)
const currentModel = shallowRef(null)
const groundGroup = shallowRef(null)

const raycaster = new THREE.Raycaster()
const mouse = new THREE.Vector2()
const modelCenter = new THREE.Vector3(0, 0, 0)
const fallbackModelPath = `/api/building/models/${encodeURIComponent('\u4e94\u95f4\u6b47\u5c71\u5468\u56f4\u5eca.glb')}`
const HIGHLIGHT_COLOR = new THREE.Color(0xd84d3a)
const HOVER_EMISSIVE = new THREE.Color(0x6f3a1f)

let animFrameId = null
let hoveredMesh = null
let selectedMesh = null
let meshList = []
const meshMap = new Map()
const originalMaterials = new Map()

function normalizeKey(value) {
  return String(value || '')
    .toLowerCase()
    .replace(/\.\d+\/\d+#\d+\/\d+$/g, '')
    .replace(/#\d+\/\d+$/g, '')
    .replace(/\/\d+$/g, '')
    .replace(/\.\d+$/g, '')
    .replace(/\s+/g, '')
    .trim()
}

function addMeshIndex(key, mesh) {
  const normalized = normalizeKey(key)
  if (normalized) meshMap.set(`norm:${normalized}`, mesh)
}

// 初始化 Three.js 的基础场景：渲染器、相机、轨道控制器、灯光、地面和默认模型。
function initScene() {
  const element = containerRef.value
  const width = element.clientWidth
  const height = element.clientHeight

  const webglRenderer = new THREE.WebGLRenderer({
    canvas: canvasRef.value,
    antialias: true,
    alpha: true,
    powerPreference: 'high-performance',
  })
  webglRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  webglRenderer.setSize(width, height)
  webglRenderer.shadowMap.enabled = true
  webglRenderer.shadowMap.type = THREE.PCFSoftShadowMap
  webglRenderer.toneMapping = THREE.ACESFilmicToneMapping
  webglRenderer.toneMappingExposure = 1.1
  webglRenderer.outputColorSpace = THREE.SRGBColorSpace
  renderer.value = webglRenderer

  const sc = new THREE.Scene()
  sc.background = new THREE.Color(0xf5efe4)
  sc.fog = new THREE.Fog(0xf5efe4, 18, 42)
  scene.value = sc

  const cam = new THREE.PerspectiveCamera(42, width / height, 0.1, 300)
  cam.position.set(7, 5, 8)
  camera.value = cam

  const orbit = new OrbitControls(cam, webglRenderer.domElement)
  orbit.enableDamping = true
  orbit.dampingFactor = 0.07
  orbit.screenSpacePanning = true
  orbit.minDistance = 2
  orbit.maxDistance = 80
  orbit.maxPolarAngle = Math.PI * 0.48
  orbit.target.set(0, 1.4, 0)
  controls.value = orbit

  addLights(sc)
  addStage(sc)
  addAxes(sc)
  loadActiveModel(props.modelPath || fallbackModelPath)
  startLoop()
}

// 场景灯光配置：半球光负责环境亮度，主光/补光/轮廓光负责增强模型层次。
function addLights(sc) {
  sc.add(new THREE.HemisphereLight(0xfff7e6, 0x5f422c, 1.35))

  const keyLight = new THREE.DirectionalLight(0xfff1d6, 2.1)
  keyLight.position.set(10, 14, 8)
  keyLight.castShadow = true
  keyLight.shadow.mapSize.set(2048, 2048)
  keyLight.shadow.camera.near = 0.5
  keyLight.shadow.camera.far = 60
  keyLight.shadow.camera.left = -14
  keyLight.shadow.camera.right = 14
  keyLight.shadow.camera.top = 14
  keyLight.shadow.camera.bottom = -14
  sc.add(keyLight)

  const fillLight = new THREE.PointLight(0xd98254, 0.9, 40)
  fillLight.position.set(-8, 5, -4)
  sc.add(fillLight)

  const rimLight = new THREE.SpotLight(0xffffff, 1.1, 50, Math.PI / 5, 0.35, 1)
  rimLight.position.set(-10, 12, 10)
  rimLight.target.position.set(0, 1.5, 0)
  sc.add(rimLight)
  sc.add(rimLight.target)
}

// 添加展示舞台，包括圆形地面、装饰环和网格参考线，让模型不悬空。
function addStage(sc) {
  const stage = new THREE.Group()

  const floorMaterial = new THREE.MeshStandardMaterial({
    color: 0xf0e6d5,
    roughness: 0.95,
    metalness: 0.02,
  })
  const floor = new THREE.Mesh(new THREE.CircleGeometry(16, 96), floorMaterial)
  floor.rotation.x = -Math.PI / 2
  floor.receiveShadow = true
  stage.add(floor)

  const ring = new THREE.Mesh(
    new THREE.RingGeometry(7.8, 8.3, 72),
    new THREE.MeshBasicMaterial({ color: 0xcdb699, transparent: true, opacity: 0.48, side: THREE.DoubleSide }),
  )
  ring.rotation.x = -Math.PI / 2
  ring.position.y = 0.01
  stage.add(ring)

  const grid = new THREE.GridHelper(22, 22, 0x8e6a46, 0xb69b79)
  grid.material.transparent = true
  grid.material.opacity = 0.2
  stage.add(grid)

  groundGroup.value = stage
  sc.add(stage)
}

// 坐标轴辅助线，用于在三维场景中观察 X/Y/Z 方向。
function addAxes(sc) {
  const axes = new THREE.AxesHelper(3)
  axes.visible = props.showAxes
  axesHelper.value = axes
  sc.add(axes)
}

// 加载当前选中的 GLB 模型；如果加载失败，会回退到默认模型，再失败则生成占位模型。
function loadActiveModel(path) {
  const targetPath = path || fallbackModelPath
  loadProgress.value = 0
  loadingState.value = 'loading'
  clearModel()

  const loader = new GLTFLoader()
  loader.load(
    targetPath,
    (gltf) => {
      const model = gltf.scene
      prepareModel(model)
      loadingState.value = 'idle'
    },
    (xhr) => {
      if (xhr.total) {
        loadProgress.value = Math.round((xhr.loaded / xhr.total) * 100)
      }
    },
    () => {
      if (targetPath !== fallbackModelPath) {
        loadActiveModel(fallbackModelPath)
        return
      }
      buildPlaceholderModel()
      loadingState.value = 'error'
      setTimeout(() => {
        loadingState.value = 'idle'
      }, 1800)
    },
  )
}

// 模型加载成功后的核心处理：缩放居中、收集可点击网格、建立构件到网格的映射。
function prepareModel(model) {
  model.updateMatrixWorld(true)
  const box = new THREE.Box3().setFromObject(model)
  const center = box.getCenter(new THREE.Vector3())
  const size = box.getSize(new THREE.Vector3())
  const maxDim = Math.max(size.x, size.y, size.z) || 1
  const scale = 6 / maxDim

  model.scale.setScalar(scale)
  model.position.set(-center.x * scale, -box.min.y * scale, -center.z * scale)
  model.updateMatrixWorld(true)

  meshList = []
  meshMap.clear()
  originalMaterials.clear()

  model.traverse((child) => {
    if (!child.isMesh) return
    child.castShadow = true
    child.receiveShadow = true
    child.material = normalizeMaterial(child.material)

    const componentInfo = matchComponent(child.name) || buildComponentInfoFromMesh(child)
    child.userData.componentInfo = componentInfo
    child.userData.baseMaterial = child.material.clone()

    meshList.push(child)
    originalMaterials.set(child.uuid, child.material.clone())

    if (componentInfo?.id != null) meshMap.set(`id:${componentInfo.id}`, child)
    if (componentInfo?.code) meshMap.set(`code:${String(componentInfo.code).toLowerCase()}`, child)
    if (componentInfo?.name) meshMap.set(`name:${String(componentInfo.name).toLowerCase()}`, child)
    addMeshIndex(child.name, child)
    addMeshIndex(componentInfo?.code, child)
    addMeshIndex(componentInfo?.name, child)
  })

  scene.value.add(model)
  currentModel.value = model

  const fittedBox = new THREE.Box3().setFromObject(model)
  fitCameraToBox(fittedBox)
}

// 统一材质参数，避免不同模型自带材质过亮、过暗或金属感过强。
function normalizeMaterial(material) {
  if (Array.isArray(material)) {
    return material.map((item) => normalizeMaterial(item))
  }

  const nextMaterial = material?.clone?.() || new THREE.MeshStandardMaterial({ color: 0xb78861 })
  nextMaterial.roughness = typeof nextMaterial.roughness === 'number' ? Math.min(Math.max(nextMaterial.roughness, 0.35), 1) : 0.7
  nextMaterial.metalness = typeof nextMaterial.metalness === 'number' ? Math.min(nextMaterial.metalness, 0.2) : 0.05
  return nextMaterial
}

// 根据网格名称匹配数据库构件。优先用构件编码，其次用构件名称做包含匹配。
function matchComponent(meshName) {
  if (!props.components?.length) return null
  const normalized = String(meshName || '').toLowerCase()
  const normalizedKey = normalizeKey(meshName)

  return props.components.find((component) => {
    const code = String(component.code || '').toLowerCase()
    const name = String(component.name || '').toLowerCase()
    const codeKey = normalizeKey(component.code)
    const nameKey = normalizeKey(component.name)
    return (code && normalized.includes(code))
      || (name && normalized.includes(name))
      || (codeKey && normalizedKey.includes(codeKey))
      || (nameKey && normalizedKey.includes(nameKey))
      || (nameKey && nameKey.includes(normalizedKey))
  }) || null
}

// 当模型网格没有匹配到数据库构件时，用网格自身信息生成一个临时构件说明。
function buildComponentInfoFromMesh(mesh) {
  return {
    id: null,
    name: mesh.name || '未命名构件',
    type: '构件',
    code: mesh.name || 'AUTO',
    material: mesh.material?.name || '默认材质',
  }
}

// 模型文件不可用时构建简化版古建筑，占位模型也支持点击、悬浮和选中。
function buildPlaceholderModel() {
  clearModel()

  const group = new THREE.Group()
  const wood = new THREE.MeshStandardMaterial({ color: 0x925a38, roughness: 0.78, metalness: 0.04 })
  const darkWood = new THREE.MeshStandardMaterial({ color: 0x5f3822, roughness: 0.86, metalness: 0.02 })
  const roof = new THREE.MeshStandardMaterial({ color: 0x355241, roughness: 0.66, metalness: 0.08 })

  const base = new THREE.Mesh(new THREE.BoxGeometry(6, 0.5, 4.2), darkWood)
  base.position.y = 0.25
  addInteractiveMesh(group, base, { name: '台基', type: '台基', code: 'BASE-001', material: '石材' })

  ;[
    [-2, 1.8, -1.4],
    [2, 1.8, -1.4],
    [-2, 1.8, 1.4],
    [2, 1.8, 1.4],
  ].forEach((position, index) => {
    const column = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 3.1, 20), wood)
    column.position.set(...position)
    addInteractiveMesh(group, column, {
      name: `柱${index + 1}`,
      type: '柱',
      code: `COL-00${index + 1}`,
      material: '木材',
    })
  })

  const beam = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.24, 0.26), wood)
  beam.position.set(0, 3.25, 1.4)
  addInteractiveMesh(group, beam, { name: '前檐梁', type: '梁', code: 'BEAM-001', material: '木材' })

  const beam2 = beam.clone()
  beam2.position.z = -1.4
  addInteractiveMesh(group, beam2, { name: '后檐梁', type: '梁', code: 'BEAM-002', material: '木材' })

  const roofGroup = new THREE.Group()
  const roofLeft = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.16, 2.7), roof)
  roofLeft.position.set(0, 4.2, 0.9)
  roofLeft.rotation.x = -0.48
  addInteractiveMesh(roofGroup, roofLeft, { name: '前坡屋面', type: '屋面', code: 'ROOF-001', material: '瓦面' })

  const roofRight = roofLeft.clone()
  roofRight.position.z = -0.9
  roofRight.rotation.x = 0.48
  addInteractiveMesh(roofGroup, roofRight, { name: '后坡屋面', type: '屋面', code: 'ROOF-002', material: '瓦面' })

  const ridge = new THREE.Mesh(new THREE.BoxGeometry(6.6, 0.18, 0.18), roof)
  ridge.position.set(0, 4.85, 0)
  addInteractiveMesh(roofGroup, ridge, { name: '屋脊', type: '屋面', code: 'RIDGE-001', material: '瓦面' })

  group.add(roofGroup)
  group.position.y = 0.02
  scene.value.add(group)
  currentModel.value = group

  const box = new THREE.Box3().setFromObject(group)
  fitCameraToBox(box)
}

// 给占位模型中的几何体补充交互信息，并加入统一的网格索引。
function addInteractiveMesh(group, mesh, info) {
  mesh.castShadow = true
  mesh.receiveShadow = true
  mesh.userData.componentInfo = info
  mesh.material = normalizeMaterial(mesh.material)
  mesh.userData.baseMaterial = mesh.material.clone()
  group.add(mesh)
  meshList.push(mesh)
  originalMaterials.set(mesh.uuid, mesh.material.clone())
  if (info?.id != null) meshMap.set(`id:${info.id}`, mesh)
  if (info?.code) meshMap.set(`code:${String(info.code).toLowerCase()}`, mesh)
  if (info?.name) meshMap.set(`name:${String(info.name).toLowerCase()}`, mesh)
  addMeshIndex(mesh.name, mesh)
  addMeshIndex(info?.code, mesh)
  addMeshIndex(info?.name, mesh)
}

// 根据模型包围盒自动调整相机位置，让不同大小的模型都能完整进入视野。
function fitCameraToBox(box) {
  const size = box.getSize(new THREE.Vector3())
  const center = box.getCenter(new THREE.Vector3())
  modelCenter.copy(center)

  const maxDim = Math.max(size.x, size.y, size.z) || 1
  const distance = maxDim / (2 * Math.tan(THREE.MathUtils.degToRad(camera.value.fov / 2)))

  camera.value.position.set(center.x + distance * 0.85, center.y + distance * 0.55, center.z + distance * 1.05)
  camera.value.near = Math.max(0.1, distance / 100)
  camera.value.far = Math.max(200, distance * 20)
  camera.value.updateProjectionMatrix()

  controls.value.target.copy(center)
  controls.value.update()
}

// 卸载当前模型并释放几何体、材质和索引数据，避免切换模型时产生内存泄漏。
function clearModel() {
  if (!currentModel.value || !scene.value) {
    meshList = []
    meshMap.clear()
    originalMaterials.clear()
    selectedMesh = null
    hoveredMesh = null
    return
  }

  scene.value.remove(currentModel.value)
  currentModel.value.traverse((child) => {
    if (child.isMesh) {
      child.geometry?.dispose?.()
      disposeMaterial(child.material)
    }
  })

  currentModel.value = null
  meshList = []
  meshMap.clear()
  originalMaterials.clear()
  selectedMesh = null
  hoveredMesh = null
}

// 材质可能是单个对象，也可能是数组；这里统一递归释放。
function disposeMaterial(material) {
  if (Array.isArray(material)) {
    material.forEach((item) => disposeMaterial(item))
    return
  }
  material?.dispose?.()
}

// 控制单个网格的视觉状态：默认、悬浮、选中。选中时使用红色高亮。
function applyMeshState(mesh, state) {
  if (!mesh) return
  const original = originalMaterials.get(mesh.uuid)
  if (!original) return

  const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
  const originals = Array.isArray(original) ? original : [original]

  materials.forEach((material, index) => {
    const source = originals[index] || originals[0]
    if (!material || !source) return

    if (source.color && material.color) material.color.copy(source.color)
    if ('emissive' in material && source.emissive) material.emissive.copy(source.emissive)
    if ('emissiveIntensity' in material && 'emissiveIntensity' in source) {
      material.emissiveIntensity = source.emissiveIntensity
    }
  })

  if (state === 'hover') {
    materials.forEach((material) => {
      if ('emissive' in material) {
        material.emissive.copy(HOVER_EMISSIVE)
        material.emissiveIntensity = 0.35
      }
    })
  }

  if (state === 'selected') {
    materials.forEach((material) => {
      if (material.color) material.color.copy(HIGHLIGHT_COLOR)
      if ('emissive' in material) {
        material.emissive.copy(HIGHLIGHT_COLOR)
        material.emissiveIntensity = 0.32
      }
    })
  }
}

// 设置当前选中的网格，并在需要时把选中构件信息通知父组件。
function setSelectedMesh(mesh, emitEvent = true) {
  if (selectedMesh && selectedMesh !== mesh) {
    applyMeshState(selectedMesh, 'default')
  }

  selectedMesh = mesh || null
  if (selectedMesh) {
    applyMeshState(selectedMesh, 'selected')
    focusControlsTarget(selectedMesh)
    if (emitEvent) {
      emit('select', selectedMesh, selectedMesh.userData.componentInfo || buildComponentInfoFromMesh(selectedMesh))
    }
  }
}

// 选中构件后让轨道控制器的观察中心平滑靠近该构件。
function focusControlsTarget(mesh) {
  const box = new THREE.Box3().setFromObject(mesh)
  const center = box.getCenter(new THREE.Vector3())
  controls.value.target.lerp(center, 0.7)
  controls.value.update()
}

// 父组件传入构件对象时，通过 id/code/name 在 meshMap 中找到对应网格。
function findMeshByComponent(component) {
  if (!component) return null
  if (component.id != null && meshMap.has(`id:${component.id}`)) return meshMap.get(`id:${component.id}`)

  const code = String(component.code || '').toLowerCase()
  if (code && meshMap.has(`code:${code}`)) return meshMap.get(`code:${code}`)

  const name = String(component.name || '').toLowerCase()
  if (name && meshMap.has(`name:${name}`)) return meshMap.get(`name:${name}`)

  const codeKey = normalizeKey(component.code)
  if (codeKey && meshMap.has(`norm:${codeKey}`)) return meshMap.get(`norm:${codeKey}`)

  const nameKey = normalizeKey(component.name)
  if (nameKey && meshMap.has(`norm:${nameKey}`)) return meshMap.get(`norm:${nameKey}`)

  const fuzzyMatch = meshList.find((mesh) => {
    const meshName = normalizeKey(mesh.name)
    const info = mesh.userData.componentInfo || {}
    const infoName = normalizeKey(info.name)
    const infoCode = normalizeKey(info.code)
    return (nameKey && (meshName.includes(nameKey) || nameKey.includes(meshName) || infoName.includes(nameKey)))
      || (codeKey && (meshName.includes(codeKey) || infoCode.includes(codeKey)))
  })
  if (fuzzyMatch) return fuzzyMatch

  return null
}

function focusComponent(component) {
  const mesh = findMeshByComponent(component)
  if (!mesh) return false
  setSelectedMesh(mesh, false)
  return true
}

// 点击画布时执行射线拾取，命中构件后设置为选中状态。
function onCanvasClick(event) {
  const mesh = pickMesh(event)
  if (!mesh) return
  setSelectedMesh(mesh)
}

// 鼠标移动时执行悬浮检测，显示提示框并给构件添加临时高亮。
function onCanvasMouseMove(event) {
  const mesh = pickMesh(event, false)

  if (hoveredMesh && hoveredMesh !== selectedMesh && hoveredMesh !== mesh) {
    applyMeshState(hoveredMesh, 'default')
  }

  if (mesh) {
    hoveredMesh = mesh
    if (hoveredMesh !== selectedMesh) {
      applyMeshState(hoveredMesh, 'hover')
    }

    const rect = canvasRef.value.getBoundingClientRect()
    const info = mesh.userData.componentInfo || buildComponentInfoFromMesh(mesh)
    hoverInfo.value = {
      label: `${info.name} · ${info.type || '构件'}`,
      pos: {
        left: `${event.clientX - rect.left + 14}px`,
        top: `${event.clientY - rect.top - 8}px`,
      },
    }
    canvasRef.value.style.cursor = 'pointer'
    return
  }

  hoveredMesh = null
  hoverInfo.value = null
  canvasRef.value.style.cursor = 'default'
}

// Three.js 射线拾取：把鼠标屏幕坐标转换为标准设备坐标，再检测命中的网格。
function pickMesh(event, updateCursor = true) {
  const rect = canvasRef.value.getBoundingClientRect()
  mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
  mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1

  raycaster.setFromCamera(mouse, camera.value)
  const hits = raycaster.intersectObjects(meshList, false)

  if (!hits.length) {
    if (updateCursor) canvasRef.value.style.cursor = 'default'
    return null
  }

  return hits[0].object
}

// 工具栏：重置相机到完整查看模型的位置。
function resetCamera() {
  if (!currentModel.value) return
  fitCameraToBox(new THREE.Box3().setFromObject(currentModel.value))
}

// 工具栏：在线框/实体显示之间切换，便于观察模型结构。
function toggleWireframe() {
  meshList.forEach((mesh) => {
    const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
    materials.forEach((material) => {
      material.wireframe = !material.wireframe
    })
  })
}

// 工具栏：显示或隐藏坐标轴辅助线。
function toggleAxes() {
  if (axesHelper.value) axesHelper.value.visible = !axesHelper.value.visible
}

// 工具栏：控制 OrbitControls 的自动旋转。
function toggleAutoRotate() {
  autoRotateEnabled.value = !autoRotateEnabled.value
  if (controls.value) {
    controls.value.autoRotate = autoRotateEnabled.value
    controls.value.autoRotateSpeed = 1.1
  }
}

// 工具栏：让三维查看器进入或退出浏览器全屏。
function toggleFullscreen() {
  const element = containerRef.value
  if (!document.fullscreenElement) {
    element.requestFullscreen?.()
  } else {
    document.exitFullscreen?.()
  }
}

// 容器尺寸变化时同步更新相机比例和渲染器尺寸，保证画面不拉伸。
function onResize() {
  const element = containerRef.value
  if (!element || !camera.value || !renderer.value) return
  const width = element.clientWidth
  const height = element.clientHeight

  camera.value.aspect = width / height
  camera.value.updateProjectionMatrix()
  renderer.value.setSize(width, height)
  renderer.value.setPixelRatio(Math.min(window.devicePixelRatio, 2))
}

// 渲染循环：每一帧更新控制器并重新绘制 Three.js 场景。
function startLoop() {
  const renderLoop = () => {
    animFrameId = requestAnimationFrame(renderLoop)
    controls.value?.update()
    renderer.value?.render(scene.value, camera.value)
  }
  renderLoop()
}

// 父组件切换模型路径时，重新加载对应 GLB。
watch(
  () => props.modelPath,
  (nextPath) => {
    if (!scene.value) return
    loadActiveModel(nextPath || fallbackModelPath)
  },
)

// 父组件从构件列表中选中构件时，同步高亮三维模型中的对应网格。
watch(
  () => props.selectedComponent,
  (component) => {
    if (!component) {
      if (selectedMesh) {
        applyMeshState(selectedMesh, 'default')
        selectedMesh = null
      }
      return
    }

    const mesh = findMeshByComponent(component)
    if (mesh) {
      setSelectedMesh(mesh, false)
    }
  },
  { deep: true },
)

// 组件挂载后创建 Three.js 场景，并绑定画布交互事件。
onMounted(() => {
  initScene()
  canvasRef.value.addEventListener('click', onCanvasClick)
  canvasRef.value.addEventListener('mousemove', onCanvasMouseMove)
  canvasRef.value.addEventListener('mouseleave', () => {
    if (hoveredMesh && hoveredMesh !== selectedMesh) {
      applyMeshState(hoveredMesh, 'default')
    }
    hoveredMesh = null
    hoverInfo.value = null
    canvasRef.value.style.cursor = 'default'
  })
  window.addEventListener('resize', onResize)
})

// 组件销毁时停止动画、解绑事件并释放 Three.js 资源。
onUnmounted(() => {
  cancelAnimationFrame(animFrameId)
  canvasRef.value?.removeEventListener('click', onCanvasClick)
  canvasRef.value?.removeEventListener('mousemove', onCanvasMouseMove)
  window.removeEventListener('resize', onResize)
  controls.value?.dispose()
  renderer.value?.dispose()
  clearModel()
})

// 暴露给父组件调用的控制方法，比如三维页面右侧操作按钮可以触发这些函数。
defineExpose({
  focusComponent,
  resetCamera,
  toggleAutoRotate,
  toggleAxes,
  toggleFullscreen,
  toggleWireframe,
})
</script>

<style scoped>
.viewer-root {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 480px;
  overflow: hidden;
  border-radius: inherit;
  background:
    radial-gradient(circle at top, rgba(255, 255, 255, 0.96), rgba(255, 247, 236, 0.55) 35%, transparent 60%),
    linear-gradient(180deg, #f8f0e4 0%, #efe3cf 100%);
}

.viewer-canvas {
  display: block;
  width: 100% !important;
  height: 100% !important;
}

.loading-mask {
  position: absolute;
  inset: 0;
  z-index: 12;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 250, 243, 0.74);
  backdrop-filter: blur(4px);
}

.loading-inner {
  padding: 18px 20px;
  border-radius: 16px;
  text-align: center;
  background: rgba(255, 255, 255, 0.8);
  color: var(--color-primary);
  box-shadow: 0 18px 36px rgba(92, 58, 33, 0.14);
}

.loading-spinner {
  width: 42px;
  height: 42px;
  margin: 0 auto 12px;
  border-radius: 50%;
  border: 3px solid rgba(92, 58, 33, 0.16);
  border-top-color: var(--color-accent);
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: 13px;
}

.viewer-hud {
  position: absolute;
  z-index: 6;
}

.viewer-hud--top-left {
  top: 18px;
  left: 18px;
}

.viewer-hud--bottom-left {
  left: 18px;
  bottom: 18px;
}

.hud-card {
  max-width: 260px;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.72);
  color: var(--color-primary);
  border: 1px solid rgba(216, 202, 173, 0.75);
  box-shadow: 0 12px 26px rgba(92, 58, 33, 0.1);
  backdrop-filter: blur(8px);
}

.hud-title {
  font-size: 12px;
  font-weight: 700;
  margin-bottom: 4px;
}

.hud-text {
  font-size: 12px;
  color: var(--color-text-sub);
  line-height: 1.6;
}

.hud-pills {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.hud-pill {
  display: inline-flex;
  align-items: center;
  padding: 8px 12px;
  border-radius: 999px;
  background: rgba(46, 26, 13, 0.74);
  color: #fff6ea;
  font-size: 12px;
  box-shadow: 0 10px 18px rgba(0, 0, 0, 0.14);
}

.viewer-toolbar {
  position: absolute;
  right: 18px;
  bottom: 18px;
  z-index: 8;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.tool-btn {
  width: 42px;
  height: 42px;
  border: none;
  border-radius: 12px;
  background: rgba(46, 26, 13, 0.82);
  color: #fff6ea;
  font-size: 17px;
  cursor: pointer;
  box-shadow: 0 12px 22px rgba(0, 0, 0, 0.18);
  backdrop-filter: blur(6px);
  transition: transform var(--transition), background var(--transition);
}

.tool-btn:hover {
  transform: translateY(-1px) scale(1.02);
  background: rgba(140, 47, 47, 0.9);
}

.hover-tooltip {
  position: absolute;
  z-index: 9;
  pointer-events: none;
  padding: 8px 12px;
  border-radius: 10px;
  background: rgba(37, 23, 14, 0.9);
  color: #fff6ea;
  font-size: 12px;
  white-space: nowrap;
  box-shadow: 0 8px 18px rgba(0, 0, 0, 0.18);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.24s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 768px) {
  .viewer-toolbar {
    flex-direction: row;
    right: 12px;
    left: 12px;
    bottom: 12px;
    justify-content: flex-end;
  }

  .viewer-hud--top-left,
  .viewer-hud--bottom-left {
    left: 12px;
  }

  .viewer-hud--top-left {
    top: 12px;
  }

  .viewer-hud--bottom-left {
    bottom: 66px;
  }

  .hud-card {
    max-width: 220px;
  }
}
</style>

