<template>
  <div class="home-page">
    <!-- Hero区域 -->
    <section class="hero-section">
      <div class="hero-bg">
        <div class="hero-bg-layer-1"></div>
        <div class="hero-bg-layer-2"></div>
      </div>
      <div class="hero-content">
        <div class="hero-text">
          <div class="hero-badge">v2.0 智能升级</div>
          <h1 class="hero-title">医药知识图谱系统</h1>
          <p class="hero-subtitle">基于深度学习的生物医药大数据智能分析与预测平台</p>
          <p class="hero-description">
            集成实体识别、关系抽取、知识图谱可视化等功能<br>
            为医药研究提供全面的数据支持和智能分析
          </p>
          <div class="hero-actions">
            <a-button type="primary" size="large" @click="$router.push('/graph')" class="hero-btn-primary">
              <template #icon><RocketOutlined /></template>
              探索知识图谱
            </a-button>
            <a-button size="large" @click="$router.push('/about')" class="hero-btn-secondary">
              <template #icon><InfoCircleOutlined /></template>
              了解更多
            </a-button>
          </div>
        </div>
        <div class="hero-stats">
          <div class="stat-item">
            <div class="stat-icon">
              <DatabaseOutlined />
            </div>
            <div class="stat-number">{{ formatNumber(statistics.entityCount || 0) }}</div>
            <div class="stat-label">实体总数</div>
          </div>
          <div class="stat-item">
            <div class="stat-icon">
              <LinkOutlined />
            </div>
            <div class="stat-number">{{ formatNumber(statistics.relationCount || 0) }}</div>
            <div class="stat-label">关系总数</div>
          </div>
          <div class="stat-item">
            <div class="stat-icon">
              <MedicineBoxOutlined />
            </div>
            <div class="stat-number">{{ formatNumber(statistics.diseaseCount || 0) }}</div>
            <div class="stat-label">疾病数量</div>
          </div>
          <div class="stat-item">
            <div class="stat-icon">
              <ExperimentOutlined />
            </div>
            <div class="stat-number">{{ formatNumber(statistics.drugCount || 0) }}</div>
            <div class="stat-label">药品数量</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 核心功能模块 -->
    <section class="features-section">
      <div class="section-header">
        <div class="section-badge">核心功能</div>
        <h2 class="section-title">全方位医药数据分析与可视化工具</h2>
        <p class="section-subtitle">智能化、专业化的医药知识处理平台</p>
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
        <div class="section-badge">数据洞察</div>
        <h2 class="section-title">直观展示医药知识图谱数据结构</h2>
        <p class="section-subtitle">多维度数据可视化分析，助力科研决策</p>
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
        <div class="section-badge">快速开始</div>
        <h2 class="section-title">选择您感兴趣的功能模块</h2>
        <p class="section-subtitle">高效便捷的医药知识探索入口</p>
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

    <!-- 医疗研究案例 -->
    <section class="research-section">
      <div class="section-header">
        <div class="section-badge">研究案例</div>
        <h2 class="section-title">医药知识图谱应用实例</h2>
        <p class="section-subtitle">展示系统在真实医药研究中的应用价值</p>
      </div>

      <div class="research-cards">
        <div class="research-card" v-for="(caseItem, index) in researchCases" :key="index">
          <div class="research-image" :style="{ backgroundImage: `url(${caseItem.image})` }"></div>
          <div class="research-content">
            <div class="research-badge">{{ caseItem.category }}</div>
            <h3>{{ caseItem.title }}</h3>
            <p>{{ caseItem.description }}</p>
            <a-button type="primary" size="small" @click="navigateTo(caseItem.link)">
              查看详情
            </a-button>
          </div>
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
  ArrowRightOutlined,
  DatabaseOutlined as DatabaseOutlined2,
  MedicineBoxOutlined as MedicineBoxOutlined2,
  ExperimentOutlined as ExperimentOutlined2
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

// 格式化数字，添加千位分隔符
const formatNumber = (num) => {
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

// 核心功能列表 - 优化渐变色为医疗主题色系
const features = [
  {
    title: '实体识别',
    description: '从医疗文本中智能识别疾病、症状、药品等实体',
    icon: SearchOutlined,
    path: '/entity',
    gradient: 'linear-gradient(135deg, #2A9D8F 0%, #52B7B0 100%)' // 医疗青渐变
  },
  {
    title: '关系抽取',
    description: '自动分析实体间关系，构建完整知识网络',
    icon: LinkOutlined,
    path: '/relation',
    gradient: 'linear-gradient(135deg, #81C784 0%, #A5D6A7 100%)' // 生命绿渐变
  },
  {
    title: '知识更新',
    description: '支持增量更新，维护知识图谱时效性',
    icon: DatabaseOutlined2,
    path: '/knowledge',
    gradient: 'linear-gradient(135deg, #4FC3F7 0%, #81D4FA 100%)' // 信息蓝渐变
  },
  {
    title: '知识图谱',
    description: '可视化展示医药知识图谱网络结构',
    icon: ProjectOutlined,
    path: '/graph',
    gradient: 'linear-gradient(135deg, #2A9D8F 0%, #81C784 100%)' // 主色到辅助色渐变
  },
  {
    title: 'PDB解析',
    description: '蛋白质结构解析与3D可视化展示',
    icon: FileTextOutlined,
    path: '/pdb',
    gradient: 'linear-gradient(135deg, #FFB74D 0%, #FFCC80 100%)' // 警告橙渐变
  },
  {
    title: '药物查询',
    description: 'DrugBank数据库查询，获取药物详细信息',
    icon: MedicineBoxOutlined2,
    path: '/drug-query',
    gradient: 'linear-gradient(135deg, #E57373 0%, #EF9A9A 100%)' // 错误红渐变（柔和版）
  },
  {
    title: '交互预测',
    description: '基于多模态特征的药物相互作用预测',
    icon: ExperimentOutlined2,
    path: '/drug-interaction',
    gradient: 'linear-gradient(135deg, #52B7B0 0%, #81C784 100%)' // 青到绿渐变
  },
  {
    title: '基因分析',
    description: '癌症基因组数据分析与表达量对比',
    icon: ClusterOutlined,
    path: '/gene-expression',
    gradient: 'linear-gradient(135deg, #A5D6A7 0%, #C5E1A5 100%)' // 浅绿渐变
  }
]

// 快速入口 - 优化渐变色为医疗主题色系
const quickAccess = [
  {
    title: '浏览知识图谱',
    description: '探索医药实体关系网络',
    icon: ProjectOutlined,
    path: '/graph',
    color: 'linear-gradient(135deg, #2A9D8F 0%, #52B7B0 100%)' // 医疗青渐变
  },
  {
    title: '查询药物信息',
    description: '快速获取药物详细资料',
    icon: MedicineBoxOutlined,
    path: '/drug-query',
    color: 'linear-gradient(135deg, #81C784 0%, #A5D6A7 100%)' // 生命绿渐变
  },
  {
    title: '预测药物交互',
    description: 'AI驱动的药物相互作用分析',
    icon: ExperimentOutlined,
    path: '/drug-interaction',
    color: 'linear-gradient(135deg, #4FC3F7 0%, #81D4FA 100%)' // 信息蓝渐变
  }
]

// 研究案例
const researchCases = [
  {
    category: '癌症研究',
    title: '基于知识图谱的药物-靶点关系分析',
    description: '利用知识图谱技术分析抗癌药物与靶点蛋白的相互作用关系，加速新药研发进程。',
    image: '/public/research/cancer-research.jpg',
    link: '/research/cancer-drug-target'
  },
  {
    category: '传染病学',
    title: 'COVID-19病毒传播路径建模',
    description: '构建病毒传播知识图谱，模拟不同干预措施对疫情传播的影响，为公共卫生决策提供支持。',
    image: '/public/research/covid-modeling.jpg',
    link: '/research/covid-spread'
  },
  {
    category: '药物研发',
    title: '多组学数据驱动的药物重定位',
    description: '整合基因组学、蛋白质组学等多组学数据，通过知识图谱挖掘药物新适应症，提高药物研发效率。',
    image: '/public/research/drug-repositioning.jpg',
    link: '/research/drug-repositioning'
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
        formatter: '{b}: {c} ({d}%)',
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        borderColor: '#2A9D8F',
        borderWidth: 1,
        textStyle: {
          color: '#1A1A1A'
        }
      },
      legend: {
        orient: 'vertical',
        right: 10,
        top: 'center',
        type: 'scroll',
        textStyle: { 
          fontSize: 12,
          color: '#4A4A4A'
        },
        pageIconColor: '#2A9D8F',
        pageTextStyle: {
          color: '#2A9D8F'
        }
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
            fontSize: 11,
            color: '#4A4A4A'
          },
          emphasis: {
            label: {
              show: true,
              fontSize: '14',
              fontWeight: 'bold',
              color: '#2A9D8F'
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
        axisPointer: { type: 'shadow' },
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        borderColor: '#2A9D8F',
        borderWidth: 1,
        textStyle: {
          color: '#1A1A1A'
        }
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
          fontSize: 11,
          color: '#4A4A4A'
        },
        axisLine: {
          lineStyle: {
            color: '#E0E0E0'
          }
        }
      },
      yAxis: {
        type: 'value',
        name: '数量',
        nameTextStyle: {
          color: '#4A4A4A'
        },
        axisLine: {
          lineStyle: {
            color: '#E0E0E0'
          }
        },
        splitLine: {
          lineStyle: {
            color: '#F0F0F0'
          }
        }
      },
      series: [
        {
          name: '关系数量',
          type: 'bar',
          data: relationTypeData.map(item => item.value),
          label: {
            show: true,
            position: 'top',
            fontSize: 10,
            color: '#4A4A4A'
          },
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#2A9D8F' },
              { offset: 1, color: '#52B7B0' }
            ]),
            borderRadius: [4, 4, 0, 0]
          }
        }
      ]
    })
  }
}

const navigateTo = (path) => {
  router.push(path)
}

// 窗口resize处理函数
const handleResize = () => {
  entityChart?.resize()
  relationChart?.resize()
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
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  // 销毁图表实例
  entityChart?.dispose()
  relationChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
/**
 * ================================================================================
 * HomeView.vue - 首页样式优化（医疗专业版）
 * ================================================================================
 */

.home-page {
  min-height: 100vh;
  background: linear-gradient(180deg, var(--bg-secondary) 0%, var(--white) 100%);
}

/* Hero区域 - 优化渐变和动画 */
.hero-section {
  position: relative;
  min-height: 650px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 25%, var(--primary-light) 50%, var(--accent-color) 75%, var(--accent-light) 100%);
  background-size: 400% 400%;
  animation: gradientShift 15s ease infinite;
}

.hero-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.hero-bg-layer-1 {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.08'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
  opacity: 0.4;
  animation: float 20s ease-in-out infinite;
}

.hero-bg-layer-2 {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: url("data:image/svg+xml,%3Csvg width='40' height='40' viewBox='0 0 40 40' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Cpath d='M20 20c0-5.5-4.5-10-10-10s-10 4.5-10 10 4.5 10 10 10 10-4.5 10-10zm10 0c0-5.5-4.5-10-10-10s-10 4.5-10 10 4.5 10 10 10 10-4.5 10-10z'/%3E%3C/g%3E%3C/svg%3E");
  opacity: 0.6;
  animation: float 25s ease-in-out infinite reverse;
}

@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-20px); }
}

.hero-content {
  position: relative;
  z-index: 1;
  max-width: 1400px;
  width: 90%;
  padding: var(--spacing-12) var(--spacing-8);
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-12);
  align-items: center;
  animation: fadeInUp 0.8s ease-out;
}

.hero-badge {
  display: inline-block;
  padding: 4px 12px;
  background-color: var(--accent-color);
  color: white;
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  margin-bottom: var(--spacing-3);
  animation: fadeIn 1s ease-out 0.1s both;
}

.hero-text {
  color: var(--white);
}

.hero-title {
  font-size: clamp(2.5rem, 5vw, 3.8rem);
  font-weight: var(--font-weight-extrabold);
  margin: 0 0 var(--spacing-5) 0;
  line-height: var(--line-height-tight);
  letter-spacing: -0.5px;
  text-shadow: 0 4px 24px rgba(0, 0, 0, 0.25);
  animation: titleReveal 1s ease-out 0.2s both;
}

@keyframes titleReveal {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.hero-subtitle {
  font-size: clamp(1.2rem, 2.5vw, 1.6rem);
  font-weight: var(--font-weight-semibold);
  margin: 0 0 var(--spacing-4) 0;
  opacity: 0.98;
  animation: fadeIn 1s ease-out 0.4s both;
}

.hero-description {
  font-size: var(--font-size-lg);
  line-height: var(--line-height-relaxed);
  margin: 0 0 var(--spacing-8) 0;
  opacity: 0.92;
  animation: fadeIn 1s ease-out 0.6s both;
}

.hero-actions {
  display: flex;
  gap: var(--spacing-4);
  flex-wrap: wrap;
  animation: slideInUp 1s ease-out 0.8s both;
}

.hero-btn-primary {
  height: 52px;
  padding: 0 var(--spacing-8);
  font-size: var(--font-size-lg);
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-semibold);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-lg);
  border: none;
  background: white;
  color: var(--primary-color);
}

.hero-btn-primary:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-xl);
  background: var(--gray-50);
}

.hero-btn-secondary {
  height: 52px;
  padding: 0 var(--spacing-8);
  font-size: var(--font-size-lg);
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-semibold);
  transition: all var(--transition-base);
  background: rgba(255, 255, 255, 0.18);
  color: var(--white);
  border: 2px solid rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(10px);
}

.hero-btn-secondary:hover {
  background: rgba(255, 255, 255, 0.28);
  border-color: var(--white);
  transform: translateY(-3px);
  box-shadow: var(--shadow-lg);
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-5);
  animation: fadeInUp 1s ease-out 1s both;
}

.stat-item {
  background: rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(12px);
  border-radius: var(--radius-xl);
  padding: var(--spacing-8) var(--spacing-6);
  text-align: center;
  color: var(--white);
  transition: all var(--transition-base);
  border: 1px solid rgba(255, 255, 255, 0.25);
  position: relative;
  overflow: hidden;
}

.stat-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.6s;
}

.stat-item:hover {
  background: rgba(255, 255, 255, 0.28);
  transform: translateY(-6px) scale(1.02);
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.2);
}

.stat-item:hover::before {
  left: 100%;
}

.stat-icon {
  font-size: 24px;
  margin-bottom: var(--spacing-2);
  opacity: 0.9;
}

.stat-number {
  font-size: clamp(2rem, 4vw, 2.8rem);
  font-weight: var(--font-weight-extrabold);
  margin-bottom: var(--spacing-2);
  letter-spacing: 1px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.stat-label {
  font-size: var(--font-size-base);
  opacity: 0.92;
  font-weight: var(--font-weight-medium);
}

/* Section通用样式 - 优化间距和排版 */
.features-section,
.visualization-section,
.quick-access-section,
.research-section {
  padding: var(--spacing-12) var(--spacing-8);
  max-width: 1400px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  margin-bottom: var(--spacing-12);
  animation: fadeInUp 0.6s ease-out;
}

.section-badge {
  display: inline-block;
  padding: 4px 12px;
  background-color: var(--primary-100);
  color: var(--primary-color);
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  margin-bottom: var(--spacing-3);
}

.section-title {
  font-size: clamp(2rem, 4vw, 2.8rem);
  font-weight: var(--font-weight-extrabold);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0 0 var(--spacing-3) 0;
  letter-spacing: -0.5px;
}

.section-subtitle {
  font-size: var(--font-size-lg);
  color: var(--text-secondary);
  margin: 0;
  line-height: var(--line-height-relaxed);
}

/* 功能卡片 - 增强悬停效果和视觉层次 */
.feature-card {
  border-radius: var(--radius-xl);
  height: 100%;
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  cursor: pointer;
  position: relative;
  overflow: hidden;
  border: 1px solid var(--border-light);
  background: var(--white);
}

.feature-card::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--primary-gradient);
  opacity: 0;
  transition: opacity var(--transition-base);
  z-index: 0;
}

.feature-card:hover {
  transform: translateY(-10px);
  box-shadow: var(--shadow-xl);
  border-color: var(--primary-light);
}

.feature-card:hover::after {
  opacity: 0.03;
}

:deep(.feature-card .ant-card-body) {
  padding: var(--spacing-8) var(--spacing-6);
  text-align: center;
  position: relative;
  z-index: 1;
}

.feature-icon-wrapper {
  width: 88px;
  height: 88px;
  margin: 0 auto var(--spacing-6);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-base);
  box-shadow: var(--shadow-md);
}

.feature-card:hover .feature-icon-wrapper {
  transform: scale(1.12) rotate(8deg);
  box-shadow: var(--shadow-lg);
}

.feature-icon {
  font-size: 2.8rem;
  color: var(--white);
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.15));
}

.feature-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-3) 0;
  transition: color var(--transition-fast);
}

.feature-card:hover .feature-title {
  color: var(--primary-color);
}

.feature-description {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  line-height: var(--line-height-relaxed);
  margin: 0 0 var(--spacing-4) 0;
}

.feature-arrow {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: var(--radius-full);
  background: var(--primary-50);
  color: var(--primary-color);
  font-size: 1.3rem;
  transition: all var(--transition-base);
  box-shadow: var(--shadow-xs);
}

.feature-card:hover .feature-arrow {
  background: var(--primary-gradient);
  color: var(--white);
  transform: translateX(6px);
  box-shadow: var(--shadow-primary);
}

/* 图表卡片 - 优化边框和阴影 */
.chart-card {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
}

.chart-card:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-2px);
}

:deep(.chart-card .ant-card-head) {
  border-bottom: 2px solid var(--primary-100);
  padding: 0 var(--spacing-6);
  min-height: 68px;
}

:deep(.chart-card .ant-card-head-title) {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
}

:deep(.chart-card .ant-card-body) {
  padding: var(--spacing-6);
}

.chart-container {
  height: 420px;
  width: 100%;
}

/* 快速入口 - 增强渐变背景 */
.quick-access-section {
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--white) 50%, var(--accent-50) 100%);
  border-radius: var(--radius-2xl);
  margin: var(--spacing-10) auto;
  border: 1px solid var(--border-light);
}

.access-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: var(--spacing-6);
}

.access-card {
  background: var(--white);
  border-radius: var(--radius-xl);
  padding: var(--spacing-8) var(--spacing-6);
  text-align: center;
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  cursor: pointer;
  border: 1px solid var(--border-light);
  position: relative;
  overflow: hidden;
}

.access-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--primary-gradient);
  transform: scaleX(0);
  transition: transform var(--transition-base);
}

.access-card:hover {
  transform: translateY(-8px);
  box-shadow: var(--shadow-xl);
  border-color: var(--primary-light);
}

.access-card:hover::before {
  transform: scaleX(1);
}

.access-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto var(--spacing-5);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.2rem;
  color: var(--white);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-md);
}

.access-card:hover .access-icon {
  transform: scale(1.15) rotate(-8deg);
  box-shadow: var(--shadow-lg);
}

.access-card h3 {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-2) 0;
  transition: color var(--transition-fast);
}

.access-card:hover h3 {
  color: var(--primary-color);
}

.access-card p {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0;
  line-height: var(--line-height-relaxed);
}

/* 研究案例 - 新增部分 */
.research-section {
  background-color: var(--bg-medical);
}

.research-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: var(--spacing-8);
}

.research-card {
  background: var(--white);
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  display: flex;
  flex-direction: column;
  height: 100%;
}

.research-card:hover {
  transform: translateY(-8px);
  box-shadow: var(--shadow-xl);
}

.research-image {
  height: 200px;
  background-size: cover;
  background-position: center;
  position: relative;
}

.research-content {
  padding: var(--spacing-6);
  flex-grow: 1;
  display: flex;
  flex-direction: column;
}

.research-badge {
  display: inline-block;
  padding: 4px 12px;
  background-color: var(--accent-color);
  color: white;
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  margin-bottom: var(--spacing-3);
  align-self: flex-start;
}

.research-card h3 {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-3) 0;
}

.research-card p {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0 0 var(--spacing-4) 0;
  line-height: var(--line-height-relaxed);
  flex-grow: 1;
}

/* 响应式设计 - 优化移动端体验 */
@media (max-width: 1024px) {
  .hero-content {
    grid-template-columns: 1fr;
    gap: var(--spacing-8);
  }

  .hero-title {
    font-size: 2.8rem;
  }

  .hero-stats {
    grid-template-columns: repeat(4, 1fr);
  }

  .features-section,
  .visualization-section,
  .quick-access-section,
  .research-section {
    padding: var(--spacing-10) var(--spacing-7);
  }
}

@media (max-width: 768px) {
  .hero-section {
    min-height: 550px;
  }

  .hero-content {
    padding: var(--spacing-10) var(--spacing-5);
  }

  .hero-title {
    font-size: 2.2rem;
  }

  .hero-subtitle {
    font-size: 1.2rem;
  }

  .hero-description {
    font-size: var(--font-size-base);
  }

  .hero-stats {
    grid-template-columns: repeat(2, 1fr);
    gap: var(--spacing-4);
  }

  .stat-number {
    font-size: 2rem;
  }

  .section-title {
    font-size: 2rem;
  }

  .features-section,
  .visualization-section,
  .quick-access-section,
  .research-section {
    padding: var(--spacing-8) var(--spacing-5);
  }

  .chart-container {
    height: 320px;
  }

  .access-cards {
    grid-template-columns: 1fr;
  }

  .research-cards {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .hero-section {
    min-height: 500px;
  }

  .hero-content {
    padding: var(--spacing-8) var(--spacing-4);
  }

  .hero-title {
    font-size: 1.8rem;
  }

  .hero-actions :deep(.ant-btn) {
    width: 100%;
  }

  .hero-stats {
    grid-template-columns: 1fr;
  }
}
</style>
