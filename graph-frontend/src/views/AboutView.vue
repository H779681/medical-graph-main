<template>
  <div class="about-page">
    <div class="main-container">
      <!-- 页面标题区域 -->
      <div class="page-header">
        <h1 class="page-title">关于我们</h1>
        <p class="page-subtitle">Deep-LacSite——基于深度学习的生物医药大数据智能分析与预测平台</p>
      </div>

      <!-- 平台介绍 -->
      <div class="intro-section">
        <a-card class="intro-card" :bordered="false">
          <div class="intro-content">
            <div class="intro-icon">
              <MedicineBoxOutlined />
            </div>
            <div class="intro-text">
              <h3>平台介绍</h3>
              <p>Deep-LacSite是一个基于深度学习的生物医药大数据智能分析与预测平台，致力于为大众提供一个了解疾病治疗和药物作用的便捷窗口，为生物医药领域的研究人员和从业者提供全面、准确、高效的数据分析和预测服务。</p>
            </div>
          </div>
        </a-card>
      </div>

      <!-- 三栏卡片区域 -->
      <div class="cards-section">
        <a-row :gutter="[32, 32]">
          <a-col :xs="24" :sm="24" :md="8" v-for="(card, index) in cards" :key="index">
            <a-card 
              class="feature-card"
              :bordered="false"
              hoverable
              @mouseenter="handleCardHover(index, true)"
              @mouseleave="handleCardHover(index, false)"
            >
              <div class="card-content-wrapper" :class="{ 'hover-active': hoveredIndex === index }">
                <div class="card-icon-wrapper">
                  <component :is="card.icon" class="card-icon" />
                </div>
                <h3 class="card-title">{{ card.title }}</h3>
                <p class="card-description">{{ card.description }}</p>
              </div>
            </a-card>
          </a-col>
        </a-row>
      </div>

      <!-- 技术栈展示 -->
      <div class="tech-section">
        <a-card class="tech-card" :bordered="false" title="技术架构">
          <div class="tech-grid">
            <div class="tech-item" v-for="(tech, index) in techStack" :key="index">
              <div class="tech-icon">
                <component :is="tech.icon" />
              </div>
              <div class="tech-info">
                <h4>{{ tech.name }}</h4>
                <p>{{ tech.description }}</p>
              </div>
            </div>
          </div>
        </a-card>
      </div>

      <!-- 数据统计 -->
      <div class="stats-section">
        <a-row :gutter="[24, 24]">
          <a-col :xs="12" :sm="6" v-for="(stat, index) in statistics" :key="index">
            <div class="stat-card">
              <div class="stat-number">{{ stat.number }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </a-col>
        </a-row>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import {
  MedicineBoxOutlined,
  RocketOutlined,
  TeamOutlined,
  ThunderboltOutlined,
  DatabaseOutlined,
  ApiOutlined,
  CloudOutlined,
  SafetyOutlined
} from '@ant-design/icons-vue'

const hoveredIndex = ref(null)

const cards = [
  {
    title: '平台愿景',
    description: '我们的愿景是通过先进的深度学习技术，挖掘生物医药大数据的价值，为疾病的诊断、治疗和药物研发提供有力支持，推动生物医药领域的发展。',
    icon: RocketOutlined
  },
  {
    title: '团队介绍',
    description: '我们是一群志同道合的本科生，怀揣着对生物医药和数据科学的热爱，相聚在这个项目中。在老师的悉心指导和同学们的热心帮助下，我们充分发挥各自的专业优势，将生物医药知识与数据分析、软件开发等技能相结合，共同打造了这个功能强大的平台。',
    icon: TeamOutlined
  },
  {
    title: '技术支持',
    description: '平台采用了先进的深度学习算法和大数据处理技术，确保数据的准确性和分析的高效性。同时，我们不断优化和更新平台，以提供更好的用户体验。',
    icon: ThunderboltOutlined
  }
]

const techStack = [
  {
    name: '深度学习',
    description: '基于Transformer和GNN的先进算法',
    icon: DatabaseOutlined
  },
  {
    name: '知识图谱',
    description: 'Neo4j图数据库存储和查询',
    icon: ApiOutlined
  },
  {
    name: '云计算',
    description: '高性能云服务器部署',
    icon: CloudOutlined
  },
  {
    name: '数据安全',
    description: '多层加密和安全防护机制',
    icon: SafetyOutlined
  }
]

const statistics = [
  { number: '17K+', label: '药物数据' },
  { number: '50K+', label: '关系数据' },
  { number: '100+', label: '靶点信息' },
  { number: '24/7', label: '在线服务' }
]

const handleCardHover = (index, isHover) => {
  hoveredIndex.value = isHover ? index : null
}
</script>

<style scoped>
.about-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f8faf3 0%, #ffffff 50%, #fef9e6 100%);
  padding: 60px 40px;
  font-family: 'Inter', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.main-container {
  max-width: 1400px;
  margin: 0 auto;
}

/* 页面标题 */
.page-header {
  text-align: center;
  margin-bottom: 48px;
}

.page-title {
  font-size: 3.5rem;
  font-weight: 800;
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 2px;
  margin: 0 0 16px 0;
}

.page-subtitle {
  font-size: 1.15rem;
  color: #6b7280;
  line-height: 1.8;
  max-width: 800px;
  margin: 0 auto;
}

/* 平台介绍 */
.intro-section {
  margin-bottom: 48px;
}

.intro-card {
  border-radius: 20px;
  background: #ffffff;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
}

.intro-content {
  display: flex;
  align-items: center;
  gap: 32px;
  padding: 16px;
}

.intro-icon {
  width: 100px;
  height: 100px;
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  border-radius: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.intro-icon :deep(svg) {
  font-size: 3.5rem;
  color: #ffffff;
}

.intro-text h3 {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0 0 12px 0;
}

.intro-text p {
  font-size: 1.05rem;
  line-height: 1.8;
  color: #6b7280;
  margin: 0;
}

/* 三栏卡片 */
.cards-section {
  margin-bottom: 48px;
}

.feature-card {
  border-radius: 20px;
  height: 100%;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  position: relative;
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #597737 0%, #7da058 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.feature-card:hover::before {
  opacity: 1;
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 32px rgba(89, 119, 55, 0.15);
}

:deep(.feature-card .ant-card-body) {
  padding: 0;
}

.card-content-wrapper {
  padding: 40px 32px;
  text-align: center;
  transition: all 0.3s ease;
}

.card-icon-wrapper {
  width: 80px;
  height: 80px;
  margin: 0 auto 24px;
  background: linear-gradient(135deg, #f0f7e6 0%, #e8f0d8 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.feature-card:hover .card-icon-wrapper {
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  transform: scale(1.1) rotate(5deg);
}

.card-icon {
  font-size: 2.5rem;
  color: #597737;
  transition: all 0.3s ease;
}

.feature-card:hover .card-icon {
  color: #ffffff;
  transform: scale(1.1);
}

.card-title {
  font-size: 1.4rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0 0 16px 0;
  transition: color 0.3s ease;
}

.card-description {
  font-size: 1rem;
  line-height: 1.8;
  color: #6b7280;
  margin: 0;
  transition: color 0.3s ease;
}

/* 技术栈 */
.tech-section {
  margin-bottom: 48px;
}

.tech-card {
  border-radius: 20px;
  background: #ffffff;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
}

:deep(.tech-card .ant-card-head) {
  border-bottom: 2px solid #f0f7e6;
  padding: 0 32px;
  min-height: 72px;
}

:deep(.tech-card .ant-card-head-title) {
  font-size: 1.4rem;
  font-weight: 700;
  color: #2d3748;
}

:deep(.tech-card .ant-card-body) {
  padding: 32px;
}

.tech-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;
}

.tech-item {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px;
  background: #fafbfc;
  border-radius: 16px;
  transition: all 0.3s ease;
}

.tech-item:hover {
  background: #f0f7e6;
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(89, 119, 55, 0.1);
}

.tech-icon {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.tech-icon :deep(svg) {
  font-size: 1.8rem;
  color: #ffffff;
}

.tech-info h4 {
  font-size: 1.1rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0 0 6px 0;
}

.tech-info p {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0;
  line-height: 1.6;
}

/* 数据统计 */
.stats-section {
  margin-bottom: 32px;
}

.stat-card {
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  border-radius: 16px;
  padding: 32px 24px;
  text-align: center;
  color: #ffffff;
  transition: all 0.3s ease;
  box-shadow: 0 4px 16px rgba(89, 119, 55, 0.2);
}

.stat-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 28px rgba(89, 119, 55, 0.3);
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

/* 响应式设计 */
@media (max-width: 1024px) {
  .about-page {
    padding: 40px 28px;
  }
  
  .page-title {
    font-size: 2.8rem;
  }
  
  .intro-content {
    flex-direction: column;
    text-align: center;
  }
  
  .intro-icon {
    margin: 0 auto;
  }
}

@media (max-width: 768px) {
  .about-page {
    padding: 30px 20px;
  }

  .page-title {
    font-size: 2.2rem;
  }
  
  .page-subtitle {
    font-size: 1rem;
  }
  
  .intro-icon {
    width: 80px;
    height: 80px;
  }
  
  .intro-icon :deep(svg) {
    font-size: 2.5rem;
  }
  
  .card-icon-wrapper {
    width: 64px;
    height: 64px;
  }
  
  .card-icon {
    font-size: 2rem;
  }
  
  .tech-grid {
    grid-template-columns: 1fr;
  }
  
  .stat-number {
    font-size: 2rem;
  }
}
</style>
