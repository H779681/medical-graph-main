<template>
  <div class="bio-medical-graph-view">
    <!-- 顶部工具栏 -->
    <a-card :bordered="false" class="toolbar-card">
      <a-space size="large">
        <a-input-search
          v-model:value="searchText"
          placeholder="搜索疾病、药物、基因、蛋白质..."
          style="width: 350px"
          @search="handleSearch"
          allow-clear
        >
          <template #prefix>
            <SearchOutlined />
          </template>
        </a-input-search>
        
        <a-select
          v-model:value="selectedEntityTypes"
          mode="multiple"
          placeholder="实体类型过滤"
          style="width: 250px"
          :options="entityTypeOptions"
          @change="handleFilterChange"
        />
        
        <a-button type="primary" @click="handleReset">
          <template #icon><ReloadOutlined /></template>
          重置视图
        </a-button>
        
        <a-button @click="handleExport">
          <template #icon><DownloadOutlined /></template>
          导出图谱
        </a-button>
      </a-space>
    </a-card>

    <!-- 图谱容器 -->
    <a-card :bordered="false" class="graph-card">
      <div ref="graphContainer" class="graph-container"></div>
      
      <!-- 加载状态 -->
      <div v-if="loading" class="loading-overlay">
        <a-spin size="large" tip="加载中..." />
      </div>
      
      <!-- 空状态 -->
      <a-empty v-if="!loading && graphData.nodes.length === 0" description="请输入关键词搜索实体" />
    </a-card>

    <!-- 节点详情侧边栏 -->
    <a-drawer
      v-model:open="drawerVisible"
      title="实体详情"
      placement="right"
      width="450"
      :body-style="{ padding: '24px' }"
    >
      <div v-if="selectedNode" class="node-detail">
        <a-descriptions title="基本信息" bordered :column="1" size="small">
          <a-descriptions-item label="名称">{{ selectedNode.name }}</a-descriptions-item>
          <a-descriptions-item label="类型">
            <a-tag :color="getEntityTypeColor(selectedNode.type)">
              {{ getEntityTypeName(selectedNode.type) }}
            </a-tag>
          </a-descriptions-item>
          <a-descriptions-item v-if="selectedNode.description" label="描述">
            {{ selectedNode.description }}
          </a-descriptions-item>
          <a-descriptions-item v-if="selectedNode.id" label="ID">
            {{ selectedNode.id }}
          </a-descriptions-item>
        </a-descriptions>

        <a-divider />

        <div class="relations-section">
          <h4>关联关系</h4>
          <a-list
            :data-source="nodeRelations"
            size="small"
            :pagination="{ pageSize: 10 }"
          >
            <template #renderItem="{ item }">
              <a-list-item>
                <a-list-item-meta>
                  <template #title>
                    <span>{{ item.target.name || item.source.name }}</span>
                  </template>
                  <template #description>
                    <a-tag :color="getRelationTypeColor(item.type)" size="small">
                      {{ getRelationTypeName(item.type) }}
                    </a-tag>
                  </template>
                </a-list-item-meta>
              </a-list-item>
            </template>
          </a-list>
        </div>

        <a-divider />

        <a-space direction="vertical" style="width: 100%">
          <a-button type="primary" block @click="expandNeighbors">
            <template #icon><BranchesOutlined /></template>
            展开邻居节点
          </a-button>
          <a-button block @click="fixNodePosition">
            <template #icon><PushpinOutlined /></template>
            {{ isNodeFixed ? '取消固定' : '固定位置' }}
          </a-button>
        </a-space>
      </div>
    </a-drawer>

    <!-- 图例 -->
    <a-card :bordered="false" class="legend-card">
      <div class="legend-title">图例</div>
      <div class="legend-items">
        <div v-for="(config, type) in entityTypes" :key="type" class="legend-item">
          <div 
            class="legend-color" 
            :style="{ backgroundColor: config.color }"
          ></div>
          <span>{{ config.name }}</span>
        </div>
      </div>
      <a-divider style="margin: 12px 0" />
      <div class="legend-items">
        <div v-for="(config, type) in relationTypes" :key="type" class="legend-item">
          <div 
            class="legend-line" 
            :style="{ 
              borderColor: config.color,
              borderStyle: config.style === 'dashed' ? 'dashed' : config.style === 'dotted' ? 'dotted' : 'solid'
            }"
          ></div>
          <span>{{ config.name }}</span>
        </div>
      </div>
    </a-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import { message } from 'ant-design-vue'
import axios from 'axios'
import * as d3 from 'd3'
import { 
  SearchOutlined, 
  ReloadOutlined, 
  DownloadOutlined,
  BranchesOutlined,
  PushpinOutlined
} from '@ant-design/icons-vue'
import { 
  entityTypes, 
  getEntityTypeName, 
  getEntityTypeColor,
  getEntityTypeShape,
  getEntityTypeSize
} from '../config/entityConfig'
import { 
  relationTypes, 
  getRelationTypeName, 
  getRelationTypeColor,
  getRelationDashArray
} from '../config/relationConfig'

// 状态变量
const searchText = ref('')
const selectedEntityTypes = ref([])
const graphContainer = ref(null)
const loading = ref(false)
const drawerVisible = ref(false)
const selectedNode = ref(null)
const nodeRelations = ref([])
const isNodeFixed = ref(false)
const graphData = ref({ nodes: [], links: [] })

let simulation = null
let svg = null
let width = 0
let height = 0

// 实体类型选项
const entityTypeOptions = Object.keys(entityTypes).map(type => ({
  label: entityTypes[type].name,
  value: type
}))

// 初始化图形
const initGraph = () => {
  if (!graphContainer.value) return
  
  width = graphContainer.value.clientWidth
  height = window.innerHeight - 300

  // 清除现有SVG
  d3.select(graphContainer.value).selectAll('*').remove()

  // 创建SVG
  svg = d3.select(graphContainer.value)
    .append('svg')
    .attr('width', width)
    .attr('height', height)
    .attr('viewBox', [0, 0, width, height])
    .style('max-width', '100%')
    .style('height', 'auto')

  // 创建缩放行为
  const zoom = d3.zoom()
    .scaleExtent([0.1, 4])
    .on('zoom', (event) => {
      svg.select('g').attr('transform', event.transform)
    })

  svg.call(zoom)

  // 创建主容器
  svg.append('g')

  // 创建力导向模拟
  simulation = d3.forceSimulation()
    .force('link', d3.forceLink().id(d => d.id).distance(150))
    .force('charge', d3.forceManyBody().strength(-500))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collision', d3.forceCollide().radius(d => getEntityTypeSize(d.type) + 10))
}

// 更新图形
const updateGraph = (data) => {
  if (!data || !data.nodes || !data.links) return

  graphData.value = data

  // 清除现有图形元素
  svg.select('g').selectAll('*').remove()

  // 创建连接线
  const links = svg.select('g')
    .selectAll('line')
    .data(data.links)
    .enter()
    .append('line')
    .attr('stroke', d => getRelationTypeColor(d.type))
    .attr('stroke-opacity', 0.8)
    .attr('stroke-width', 2)
    .attr('stroke-dasharray', d => getRelationDashArray(d.type))

  // 创建箭头标记（有向关系）
  const arrowDefs = svg.append('defs')
  Object.keys(relationTypes).forEach(type => {
    if (relationTypes[type].arrow) {
      arrowDefs.append('marker')
        .attr('id', `arrow-${type}`)
        .attr('viewBox', '0 -5 10 10')
        .attr('refX', 25)
        .attr('refY', 0)
        .attr('markerWidth', 6)
        .attr('markerHeight', 6)
        .attr('orient', 'auto')
        .append('path')
        .attr('d', 'M0,-5L10,0L0,5')
        .attr('fill', relationTypes[type].color)
    }
  })

  // 为有向关系添加箭头
  links.filter(d => relationTypes[d.type]?.arrow)
    .attr('marker-end', d => `url(#arrow-${d.type})`)

  // 创建节点组
  const nodes = svg.select('g')
    .selectAll('g')
    .data(data.nodes)
    .enter()
    .append('g')
    .call(d3.drag()
      .on('start', dragstarted)
      .on('drag', dragged)
      .on('end', dragended))
    .on('click', handleNodeClick)
    .on('mouseover', handleNodeMouseover)
    .on('mouseout', handleNodeMouseout)

  // 根据实体类型添加不同形状的节点
  nodes.each(function(d) {
    const shape = getEntityTypeShape(d.type)
    const size = getEntityTypeSize(d.type)
    const color = getEntityTypeColor(d.type)
    
    const node = d3.select(this)
    
    if (shape === 'circle') {
      node.append('circle')
        .attr('r', size)
        .attr('fill', color)
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
    } else if (shape === 'rect') {
      node.append('rect')
        .attr('x', -size)
        .attr('y', -size * 0.8)
        .attr('width', size * 2)
        .attr('height', size * 1.6)
        .attr('rx', 4)
        .attr('fill', color)
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
    } else if (shape === 'diamond') {
      node.append('polygon')
        .attr('points', `0,-${size} ${size},0 0,${size} -${size},0`)
        .attr('fill', color)
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
    } else if (shape === 'triangle') {
      node.append('polygon')
        .attr('points', `0,-${size} ${size},${size} -${size},${size}`)
        .attr('fill', color)
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
    } else if (shape === 'star') {
      // 五角星形状（用于Target实体）
      const points = []
      const outerRadius = size
      const innerRadius = size * 0.4
      for (let i = 0; i < 10; i++) {
        const radius = i % 2 === 0 ? outerRadius : innerRadius
        const angle = (i * Math.PI) / 5 - Math.PI / 2
        points.push(`${radius * Math.cos(angle)},${radius * Math.sin(angle)}`)
      }
      node.append('polygon')
        .attr('points', points.join(' '))
        .attr('fill', color)
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
    } else {
      // 默认圆形
      node.append('circle')
        .attr('r', size)
        .attr('fill', color)
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
    }
  })

  // 添加节点文本标签
  nodes.append('text')
    .text(d => d.name)
    .attr('text-anchor', 'middle')
    .attr('dy', d => getEntityTypeSize(d.type) + 15)
    .attr('fill', '#333')
    .style('font-size', '11px')
    .style('font-weight', '500')
    .style('pointer-events', 'none')
    .style('text-shadow', '0 1px 2px rgba(255,255,255,0.8)')

  // 添加关系标签
  svg.select('g')
    .selectAll('text.relation-label')
    .data(data.links)
    .enter()
    .append('text')
    .attr('class', 'relation-label')
    .text(d => getRelationTypeName(d.type))
    .attr('text-anchor', 'middle')
    .attr('fill', '#666')
    .style('font-size', '9px')
    .style('pointer-events', 'none')
    .style('background-color', 'rgba(255,255,255,0.9)')
    .style('padding', '1px 3px')

  // 更新力导向图
  simulation.nodes(data.nodes)
  simulation.force('link').links(data.links)
  simulation.alpha(1).restart()

  // 更新位置
  simulation.on('tick', () => {
    links
      .attr('x1', d => d.source.x)
      .attr('y1', d => d.source.y)
      .attr('x2', d => d.target.x)
      .attr('y2', d => d.target.y)

    nodes.attr('transform', d => `translate(${d.x},${d.y})`)

    svg.selectAll('text.relation-label')
      .attr('x', d => (d.source.x + d.target.x) / 2)
      .attr('y', d => (d.source.y + d.target.y) / 2)
  })
}

// 拖拽事件处理
function dragstarted(event, d) {
  if (!event.active) simulation.alphaTarget(0.3).restart()
  d.fx = d.x
  d.fy = d.y
}

function dragged(event, d) {
  d.fx = event.x
  d.fy = event.y
}

function dragended(event, d) {
  if (!event.active) simulation.alphaTarget(0)
  if (!isNodeFixed.value) {
    d.fx = null
    d.fy = null
  }
}

// 搜索处理
const handleSearch = async (value) => {
  if (!value) {
    message.warning('请输入搜索关键词')
    return
  }

  loading.value = true
  try {
    const response = await axios.get('/api/graph/search', {
      params: {
        keyword: value,
        entity_types: selectedEntityTypes.value.length > 0 ? selectedEntityTypes.value : undefined,
        limit: 50
      }
    })

    if (response.data.success) {
      updateGraph(response.data.data)
      message.success(`找到 ${response.data.data.nodes.length} 个实体`)
    } else {
      message.error(response.data.error || '搜索失败')
    }
  } catch (error) {
    console.error('搜索错误:', error)
    message.error('搜索失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

// 过滤器变化处理
const handleFilterChange = () => {
  if (graphData.value.nodes.length > 0) {
    handleSearch(searchText.value)
  }
}

// 重置视图
const handleReset = () => {
  searchText.value = ''
  selectedEntityTypes.value = []
  graphData.value = { nodes: [], links: [] }
  svg.select('g').selectAll('*').remove()
  message.info('视图已重置')
}

// 导出图谱
const handleExport = () => {
  if (graphData.value.nodes.length === 0) {
    message.warning('当前没有可导出的图谱数据')
    return
  }

  const dataStr = JSON.stringify(graphData.value, null, 2)
  const dataBlob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(dataBlob)
  const link = document.createElement('a')
  link.href = url
  link.download = `bio-medical-graph-${Date.now()}.json`
  link.click()
  URL.revokeObjectURL(url)
  message.success('图谱数据已导出')
}

// 节点点击处理
const handleNodeClick = async (event, d) => {
  selectedNode.value = d
  isNodeFixed.value = !!d.fx
  
  // 获取节点关系
  try {
    const response = await axios.get(`/api/graph/node/${d.id}/neighbors`, {
      params: { depth: 1 }
    })
    
    if (response.data.success) {
      const allLinks = [...response.data.data.links]
      nodeRelations.value = allLinks.filter(link => 
        link.source.id === d.id || link.target.id === d.id
      )
    }
  } catch (error) {
    console.error('获取节点关系失败:', error)
  }
  
  drawerVisible.value = true
}

// 节点鼠标悬停
const handleNodeMouseover = (event, d) => {
  d3.select(event.currentTarget)
    .select('circle, rect, polygon')
    .transition()
    .duration(200)
    .attr('stroke-width', 4)
    .attr('stroke', '#FFD700')
}

// 节点鼠标移出
const handleNodeMouseout = (event, d) => {
  d3.select(event.currentTarget)
    .select('circle, rect, polygon')
    .transition()
    .duration(200)
    .attr('stroke-width', 2)
    .attr('stroke', '#fff')
}

// 展开邻居节点
const expandNeighbors = async () => {
  if (!selectedNode.value) return
  
  loading.value = true
  try {
    const response = await axios.get(`/api/graph/node/${selectedNode.value.id}/neighbors`, {
      params: { depth: 2 }
    })
    
    if (response.data.success) {
      updateGraph(response.data.data)
      message.success('邻居节点已展开')
    }
  } catch (error) {
    console.error('展开邻居失败:', error)
    message.error('展开邻居失败')
  } finally {
    loading.value = false
  }
}

// 固定/取消固定节点
const fixNodePosition = () => {
  if (!selectedNode.value) return
  
  isNodeFixed.value = !isNodeFixed.value
  
  if (isNodeFixed.value) {
    selectedNode.value.fx = selectedNode.value.x
    selectedNode.value.fy = selectedNode.value.y
    message.info('节点位置已固定')
  } else {
    selectedNode.value.fx = null
    selectedNode.value.fy = null
    simulation.alpha(0.3).restart()
    message.info('节点位置已解锁')
  }
}

// 监听窗口大小变化
const handleResize = () => {
  if (!graphContainer.value) return
  
  width = graphContainer.value.clientWidth
  height = window.innerHeight - 300
  
  svg.attr('width', width).attr('height', height)
  simulation.force('center', d3.forceCenter(width / 2, height / 2))
  simulation.alpha(0.3).restart()
}

// 生命周期钩子
onMounted(() => {
  initGraph()
  window.addEventListener('resize', handleResize)
  
  // 初始加载示例数据（可选）
  // handleSearch('EGFR')
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  if (simulation) {
    simulation.stop()
  }
})
</script>

<style scoped>
.bio-medical-graph-view {
  min-height: calc(100vh - 120px);
  background: linear-gradient(135deg, #f8faf3 0%, #ffffff 100%);
  padding: 24px;
  position: relative;
}

.toolbar-card {
  margin-bottom: 16px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.graph-card {
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  position: relative;
  min-height: 600px;
}

.graph-container {
  width: 100%;
  height: calc(100vh - 350px);
  min-height: 500px;
  background: radial-gradient(circle at center, #fafafa 0%, #f5f5f5 100%);
  border-radius: 8px;
  overflow: hidden;
}

.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.9);
  z-index: 10;
  border-radius: 8px;
}

.node-detail {
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateX(20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.relations-section h4 {
  margin-bottom: 16px;
  color: #333;
  font-weight: 600;
}

.legend-card {
  position: fixed;
  bottom: 24px;
  left: 24px;
  width: 220px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  z-index: 100;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
}

.legend-title {
  font-weight: 600;
  font-size: 14px;
  color: #333;
  margin-bottom: 12px;
}

.legend-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #666;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 2px solid #fff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}

.legend-line {
  width: 24px;
  height: 0;
  border-top: 2px solid;
}

:deep(.ant-drawer-body) {
  padding: 24px !important;
}

:deep(.ant-descriptions-item-label) {
  font-weight: 500;
  color: #666;
}

:deep(.ant-descriptions-item-content) {
  color: #333;
}
</style>
