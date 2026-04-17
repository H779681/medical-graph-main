<template>
  <div class="home-page">
    <!-- Hero区域 -->
    <section class="hero-section">
      <div class="hero-bg"></div>
      <div class="hero-content">
        <div class="hero-text">
          <h1 class="hero-title">医药知识图谱系统</h1>
          <p class="hero-subtitle">基于深度学习的生物医药大数据智能分析与预测平台</p>
          <p class="hero-description">
            集成实体识别、关系抽取、知识图谱可视化等功能<br>
            为医药研究提供全面的数据支持和智能分析
          </p>
          <div class="hero-actions">
            <a-button type="primary" size="large" @click="$router.push('/graph')">
              <RocketOutlined /> 探索知识图谱
            </a-button>
            <a-button size="large" @click="$router.push('/about')">
              <InfoCircleOutlined /> 了解更多
            </a-button>
          </div>
        </div>
        <div class="hero-stats">
          <div class="stat-item">
            <div class="stat-number">{{ statistics.entityCount || '0' }}</div>
            <div class="stat-label">实体总数</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ statistics.relationCount || '0' }}</div>
            <div class="stat-label">关系总数</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ statistics.diseaseCount || '0' }}</div>
            <div class="stat-label">疾病数量</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ statistics.drugCount || '0' }}</div>
            <div class="stat-label">药品数量</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 核心功能模块 -->
    <section class="features-section">
      <div class="section-header">
        <h2 class="section-title">核心功能</h2>
        <p class="section-subtitle">全方位医药数据分析与可视化工具</p>
      </div>
      
      <a-row :gutter="[32, 32]">
        <a-col :xs="24" :sm="12" :md="8" :lg="6" v-for="(feature, index) in features" :key="index">
          <a-card 
            class="feature-card" 
            :bordered="false"
            hoverable
            @click="navigateTo(feature.path)"
          >
            <div class="feature-icon-wrapper" :style="{ background: feature.gradient }">
              <component :is="feature.icon" class="feature-icon" />
            </div>
            <h3 class="feature-title">{{ feature.title }}</h3>
            <p class="feature-description">{{ feature.description }}</p>
            <div class="feature-arrow">
              <ArrowRightOutlined />
            </div>
          </a-card>
        </a-col>
      </a-row>
    </section>

    <!-- 数据可视化展示 -->
    <section class="visualization-section">
      <div class="section-header">
        <h2 class="section-title">数据洞察</h2>
        <p class="section-subtitle">直观展示医药知识图谱数据结构</p>
      </div>
      
      <a-row :gutter="[24, 24]">
        <a-col :xs="24" :lg="12">
          <a-card title="实体类型分布" :bordered="false" class="chart-card">
            <div ref="entityTypeChart" class="chart-container"></div>
          </a-card>
        </a-col>
        <a-col :xs="24" :lg="12">
          <a-card title="关系类型分布" :bordered="false" class="chart-card">
            <div ref="relationTypeChart" class="chart-container"></div>
          </a-card>
        </a-col>
      </a-row>
    </section>

    <!-- 快速入口 -->
    <section class="quick-access-section">
      <div class="section-header">
        <h2 class="section-title">快速开始</h2>
        <p class="section-subtitle">选择您感兴趣的功能模块</p>
      </div>
      
      <div class="access-cards">
        <div class="access-card" v-for="(item, index) in quickAccess" :key="index" @click="navigateTo(item.path)">
          <div class="access-icon" :style="{ background: item.color }">
            <component :is="item.icon" />
          </div>
          <h3>{{ item.title }}</h3>
          <p>{{ item.description }}</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  RocketOutlined,
  InfoCircleOutlined,
  SearchOutlined,
  LinkOutlined,
  DatabaseOutlined,
  ProjectOutlined,
  FileTextOutlined,
  MedicineBoxOutlined,
  ExperimentOutlined,
  ClusterOutlined,
  ArrowRightOutlined
} from '@ant-design/icons-vue'
import axios from 'axios'
import * as echarts from 'echarts'
import { getEntityTypeName, getEntityTypeColor } from '../config/entityConfig'
import { getRelationTypeName, getRelationTypeColor } from '../config/relationConfig'

const router = useRouter()
const loading = ref(false)
const statistics = ref({
  entityCount: 0,
  relationCount: 0,
  diseaseCount: 0,
  drugCount: 0,
  entityTypeCounts: [],
  relationTypeCounts: []
})

const entityTypeChart = ref(null)
const relationTypeChart = ref(null)
let entityChart = null
let relationChart = null

// 核心功能列表
const features = [
  {
    title: '实体识别',
    description: '从医疗文本中智能识别疾病、症状、药品等实体',
    icon: SearchOutlined,
    path: '/entity',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  },
  {
    title: '关系抽取',
    description: '自动分析实体间关系，构建完整知识网络',
    icon: LinkOutlined,
    path: '/relation',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
  },
  {
    title: '知识更新',
    description: '支持增量更新，维护知识图谱时效性',
    icon: DatabaseOutlined,
    path: '/knowledge',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
  },
  {
    title: '知识图谱',
    description: '可视化展示医药知识图谱网络结构',
    icon: ProjectOutlined,
    path: '/graph',
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)'
  },
  {
    title: 'PDB解析',
    description: '蛋白质结构解析与3D可视化展示',
    icon: FileTextOutlined,
    path: '/pdb',
    gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)'
  },
  {
    title: '药物查询',
    description: 'DrugBank数据库查询，获取药物详细信息',
    icon: MedicineBoxOutlined,
    path: '/drug-query',
    gradient: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)'
  },
  {
    title: '交互预测',
    description: '基于多模态特征的药物相互作用预测',
    icon: ExperimentOutlined,
    path: '/drug-interaction',
    gradient: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)'
  },
  {
    title: '基因分析',
    description: '癌症基因组数据分析与表达量对比',
    icon: ClusterOutlined,
    path: '/gene-expression',
    gradient: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)'
  }
]

// 快速入口
const quickAccess = [
  {
    title: '浏览知识图谱',
    description: '探索医药实体关系网络',
    icon: ProjectOutlined,
    path: '/graph',
    color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  },
  {
    title: '查询药物信息',
    description: '快速获取药物详细资料',
    icon: MedicineBoxOutlined,
    path: '/drug-query',
    color: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
  },
  {
    title: '预测药物交互',
    description: 'AI驱动的药物相互作用分析',
    icon: ExperimentOutlined,
    path: '/drug-interaction',
    color: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
  }
]

const fetchStatistics = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/statistics')
    if (response.data.success) {
      statistics.value = response.data.statistics
      updateCharts()
    }
  } catch (error) {
    console.error('获取统计数据失败：', error)
  } finally {
    loading.value = false
  }
}

const updateCharts = () => {
  // 更新实体类型分布图表
  if (entityChart && statistics.value.entityTypeCounts) {
    const entityTypeData = statistics.value.entityTypeCounts.map(item => ({
      value: item.count,
      name: getEntityTypeName(item.type),
      itemStyle: { color: getEntityTypeColor(item.type) }
    }))
    
    entityChart.setOption({
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        right: 10,
        top: 'center',
        type: 'scroll',
        textStyle: { fontSize: 12 }
      },
      series: [
        {
          name: '实体类型分布',
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['40%', '50%'],
          avoidLabelOverlap: true,
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 2
          },
          label: {
            show: true,
            formatter: '{b}: {c}',
            fontSize: 11
          },
          emphasis: {
            label: {
              show: true,
              fontSize: '14',
              fontWeight: 'bold'
            }
          },
          data: entityTypeData
        }
      ]
    })
  }

  // 更新关系类型分布图表
  if (relationChart && statistics.value.relationTypeCounts) {
    const relationTypeData = statistics.value.relationTypeCounts.map(item => ({
      value: item.count,
      name: getRelationTypeName(item.type),
      itemStyle: { color: getRelationTypeColor(item.type) }
    }))
    
    relationChart.setOption({
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: relationTypeData.map(item => item.name),
        axisLabel: {
          interval: 0,
          rotate: 30,
          fontSize: 11
        }
      },
      yAxis: {
        type: 'value',
        name: '数量'
      },
      series: [
        {
          name: '关系数量',
          type: 'bar',
          data: relationTypeData.map(item => item.value),
          label: {
            show: true,
            position: 'top',
            fontSize: 10
          }
        }
      ]
    })
  }
}

const navigateTo = (path) => {
  router.push(path)
}

onMounted(() => {
  fetchStatistics()
  
  // 初始化图表
  setTimeout(() => {
    if (entityTypeChart.value) {
      entityChart = echarts.init(entityTypeChart.value)
    }
    if (relationTypeChart.value) {
      relationChart = echarts.init(relationTypeChart.value)
    }
    updateCharts()
  }, 100)

  // 监听窗口大小变化
  window.addEventListener('resize', () => {
    entityChart?.resize()
    relationChart?.resize()
  })
})

onUnmounted(() => {
  // 销毁图表实例
  entityChart?.dispose()
  relationChart?.dispose()
  window.removeEventListener('resize', () => {
    entityChart?.resize()
    relationChart?.resize()
  })
})
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: #f8faf3;
}

/* Hero区域 */
.hero-section {
  position: relative;
  min-height: 600px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: linear-gradient(135deg, #597737 0%, #7da058 50%, #a8c686 100%);
}

.hero-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
  opacity: 0.3;
}

.hero-content {
  position: relative;
  z-index: 1;
  max-width: 1400px;
  width: 90%;
  padding: 80px 40px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
}

.hero-text {
  color: #ffffff;
}

.hero-title {
  font-size: 3.5rem;
  font-weight: 800;
  margin: 0 0 20px 0;
  line-height: 1.2;
  letter-spacing: 2px;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}

.hero-subtitle {
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 16px 0;
  opacity: 0.95;
}

.hero-description {
  font-size: 1.1rem;
  line-height: 1.8;
  margin: 0 0 32px 0;
  opacity: 0.9;
}

.hero-actions {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.hero-actions :deep(.ant-btn) {
  height: 48px;
  padding: 0 32px;
  font-size: 1rem;
  border-radius: 12px;
  font-weight: 600;
}

.hero-actions :deep(.ant-btn-primary) {
  background: #ffffff;
  color: #597737;
  border: none;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.hero-actions :deep(.ant-btn-primary:hover) {
  background: #f8faf3;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}

.hero-actions :deep(.ant-btn:not(.ant-btn-primary)) {
  background: rgba(255, 255, 255, 0.15);
  color: #ffffff;
  border: 2px solid rgba(255, 255, 255, 0.5);
}

.hero-actions :deep(.ant-btn:not(.ant-btn-primary):hover) {
  background: rgba(255, 255, 255, 0.25);
  border-color: #ffffff;
  transform: translateY(-2px);
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.stat-item {
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  padding: 32px 24px;
  text-align: center;
  color: #ffffff;
  transition: all 0.3s ease;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.stat-item:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.15);
}

.stat-number {
  font-size: 2.5rem;
  font-weight: 800;
  margin-bottom: 8px;
  letter-spacing: 1px;
}

.stat-label {
  font-size: 1rem;
  opacity: 0.9;
  font-weight: 500;
}

/* Section通用样式 */
.features-section,
.visualization-section,
.quick-access-section {
  padding: 80px 40px;
  max-width: 1400px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  margin-bottom: 48px;
}

.section-title {
  font-size: 2.5rem;
  font-weight: 800;
  color: #2d3748;
  margin: 0 0 12px 0;
  letter-spacing: 1px;
}

.section-subtitle {
  font-size: 1.1rem;
  color: #6b7280;
  margin: 0;
  line-height: 1.6;
}

/* 功能卡片 */
.feature-card {
  border-radius: 20px;
  height: 100%;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 32px rgba(89, 119, 55, 0.15);
}

:deep(.feature-card .ant-card-body) {
  padding: 32px 24px;
  text-align: center;
}

.feature-icon-wrapper {
  width: 80px;
  height: 80px;
  margin: 0 auto 24px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.feature-card:hover .feature-icon-wrapper {
  transform: scale(1.1) rotate(5deg);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.feature-icon {
  font-size: 2.5rem;
  color: #ffffff;
}

.feature-title {
  font-size: 1.3rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0 0 12px 0;
}

.feature-description {
  font-size: 0.95rem;
  color: #6b7280;
  line-height: 1.6;
  margin: 0 0 16px 0;
}

.feature-arrow {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #f0f7e6;
  color: #597737;
  font-size: 1.2rem;
  transition: all 0.3s ease;
}

.feature-card:hover .feature-arrow {
  background: #597737;
  color: #ffffff;
  transform: translateX(4px);
}

/* 图表卡片 */
.chart-card {
  border-radius: 20px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

:deep(.chart-card .ant-card-head) {
  border-bottom: 2px solid #f0f7e6;
  padding: 0 24px;
  min-height: 64px;
}

:deep(.chart-card .ant-card-head-title) {
  font-size: 1.2rem;
  font-weight: 700;
  color: #2d3748;
}

:deep(.chart-card .ant-card-body) {
  padding: 24px;
}

.chart-container {
  height: 400px;
  width: 100%;
}

/* 快速入口 */
.quick-access-section {
  background: linear-gradient(135deg, #f8faf3 0%, #ffffff 100%);
  border-radius: 32px;
  margin: 40px auto;
}

.access-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
}

.access-card {
  background: #ffffff;
  border-radius: 20px;
  padding: 32px 24px;
  text-align: center;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
  cursor: pointer;
}

.access-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 28px rgba(89, 119, 55, 0.12);
}

.access-icon {
  width: 72px;
  height: 72px;
  margin: 0 auto 20px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  color: #ffffff;
  transition: all 0.3s ease;
}

.access-card:hover .access-icon {
  transform: scale(1.1) rotate(-5deg);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
}

.access-card h3 {
  font-size: 1.2rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0 0 8px 0;
}

.access-card p {
  font-size: 0.95rem;
  color: #6b7280;
  margin: 0;
  line-height: 1.6;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .hero-content {
    grid-template-columns: 1fr;
    gap: 40px;
  }
  
  .hero-title {
    font-size: 2.8rem;
  }
  
  .hero-stats {
    grid-template-columns: repeat(4, 1fr);
  }
  
  .features-section,
  .visualization-section,
  .quick-access-section {
    padding: 60px 28px;
  }
}

@media (max-width: 768px) {
  .hero-section {
    min-height: 500px;
  }
  
  .hero-content {
    padding: 60px 20px;
  }
  
  .hero-title {
    font-size: 2.2rem;
  }
  
  .hero-subtitle {
    font-size: 1.2rem;
  }
  
  .hero-description {
    font-size: 1rem;
  }
  
  .hero-stats {
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }
  
  .stat-number {
    font-size: 2rem;
  }
  
  .section-title {
    font-size: 2rem;
  }
  
  .features-section,
  .visualization-section,
  .quick-access-section {
    padding: 40px 20px;
  }
  
  .chart-container {
    height: 300px;
  }
}
</style>
