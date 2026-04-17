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
/**
 * ================================================================================
 * AboutView.vue - 关于我们页面优化（自然和谐版）
 * ================================================================================
 */

.about-page {
  min-height: 100vh;
  background: linear-gradient(180deg, var(--bg-secondary) 0%, var(--white) 100%);
  padding: var(--spacing-12) var(--spacing-8);
}

.main-container {
  max-width: 1400px;
  margin: 0 auto;
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 页面标题区域 - 应用渐变效果 */
.page-header {
  text-align: center;
  margin-bottom: var(--spacing-12);
}

.page-title {
  font-size: clamp(2.2rem, 5vw, 3.2rem);
  font-weight: var(--font-weight-extrabold);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.5px;
  margin: 0 0 var(--spacing-3) 0;
  animation: titleReveal 0.8s ease-out;
}

@keyframes titleReveal {
  from {
    opacity: 0;
    transform: translateY(-15px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.page-subtitle {
  font-size: var(--font-size-lg);
  color: var(--text-secondary);
  line-height: var(--line-height-relaxed);
  max-width: 900px;
  margin: 0 auto;
}

/* 平台介绍 - 增强卡片效果 */
.intro-section {
  margin-bottom: var(--spacing-12);
}

.intro-card {
  border-radius: var(--radius-xl);
  background: var(--white);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
}

.intro-card:hover {
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

.intro-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-8);
  padding: var(--spacing-4);
}

.intro-icon {
  width: 110px;
  height: 110px;
  background: var(--primary-gradient);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: var(--shadow-primary);
  transition: all var(--transition-base);
}

.intro-card:hover .intro-icon {
  transform: scale(1.05) rotate(-5deg);
  box-shadow: var(--shadow-lg);
}

.intro-icon :deep(svg) {
  font-size: 3.8rem;
  color: var(--white);
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.15));
}

.intro-text h3 {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-3) 0;
}

.intro-text p {
  font-size: var(--font-size-base);
  line-height: var(--line-height-relaxed);
  color: var(--text-secondary);
  margin: 0;
}

/* 三栏卡片 - 增强悬停效果 */
.cards-section {
  margin-bottom: var(--spacing-12);
}

.feature-card {
  border-radius: var(--radius-xl);
  height: 100%;
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  overflow: hidden;
  position: relative;
  border: 1px solid var(--border-light);
  background: var(--white);
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--primary-gradient);
  opacity: 0;
  transition: opacity var(--transition-base);
}

.feature-card:hover::before {
  opacity: 1;
}

.feature-card:hover {
  transform: translateY(-10px);
  box-shadow: var(--shadow-xl);
  border-color: var(--primary-light);
}

:deep(.feature-card .ant-card-body) {
  padding: 0;
}

.card-content-wrapper {
  padding: var(--spacing-10) var(--spacing-8);
  text-align: center;
  transition: all var(--transition-base);
}

.card-icon-wrapper {
  width: 88px;
  height: 88px;
  margin: 0 auto var(--spacing-6);
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--primary-100) 100%);
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-base);
  box-shadow: var(--shadow-sm);
}

.feature-card:hover .card-icon-wrapper {
  background: var(--primary-gradient);
  transform: scale(1.12) rotate(8deg);
  box-shadow: var(--shadow-primary);
}

.card-icon {
  font-size: 2.8rem;
  color: var(--primary-color);
  transition: all var(--transition-base);
}

.feature-card:hover .card-icon {
  color: var(--white);
  transform: scale(1.1);
}

.card-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-4) 0;
  transition: color var(--transition-fast);
}

.feature-card:hover .card-title {
  color: var(--primary-color);
}

.card-description {
  font-size: var(--font-size-sm);
  line-height: var(--line-height-relaxed);
  color: var(--text-secondary);
  margin: 0;
  transition: color var(--transition-fast);
}

/* 技术栈 - 优化网格布局 */
.tech-section {
  margin-bottom: var(--spacing-12);
}

.tech-card {
  border-radius: var(--radius-xl);
  background: var(--white);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
}

.tech-card:hover {
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

:deep(.tech-card .ant-card-head) {
  border-bottom: 2px solid var(--primary-100);
  padding: 0 var(--spacing-8);
  min-height: 76px;
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--white) 100%);
}

:deep(.tech-card .ant-card-head-title) {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
}

:deep(.tech-card .ant-card-body) {
  padding: var(--spacing-8);
}

.tech-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--spacing-6);
}

.tech-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-5);
  padding: var(--spacing-6);
  background: var(--bg-secondary);
  border-radius: var(--radius-lg);
  transition: all var(--transition-base);
  border: 1px solid var(--border-light);
}

.tech-item:hover {
  background: var(--primary-50);
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
  border-color: var(--primary-light);
}

.tech-icon {
  width: 64px;
  height: 64px;
  background: var(--primary-gradient);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: var(--shadow-sm);
  transition: all var(--transition-base);
}

.tech-item:hover .tech-icon {
  transform: scale(1.1) rotate(-5deg);
  box-shadow: var(--shadow-primary);
}

.tech-icon :deep(svg) {
  font-size: 2rem;
  color: var(--white);
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
}

.tech-info h4 {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-1) 0;
}

.tech-info p {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0;
  line-height: var(--line-height-relaxed);
}

/* 数据统计 - 增强渐变和阴影 */
.stats-section {
  margin-bottom: var(--spacing-8);
}

.stat-card {
  background: var(--primary-gradient);
  border-radius: var(--radius-lg);
  padding: var(--spacing-8) var(--spacing-6);
  text-align: center;
  color: var(--white);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-primary);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.2) 0%, transparent 70%);
  opacity: 0;
  transition: opacity var(--transition-base);
}

.stat-card:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: var(--shadow-lg);
}

.stat-card:hover::before {
  opacity: 1;
}

.stat-number {
  font-size: clamp(2rem, 4vw, 2.8rem);
  font-weight: var(--font-weight-extrabold);
  margin-bottom: var(--spacing-2);
  letter-spacing: 1px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  position: relative;
  z-index: 1;
}

.stat-label {
  font-size: var(--font-size-base);
  opacity: 0.95;
  font-weight: var(--font-weight-medium);
  position: relative;
  z-index: 1;
}

/* 响应式设计 - 优化移动端体验 */
@media (max-width: 1024px) {
  .about-page {
    padding: var(--spacing-10) var(--spacing-7);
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
    padding: var(--spacing-8) var(--spacing-5);
  }

  .page-title {
    font-size: 2.2rem;
  }
  
  .page-subtitle {
    font-size: var(--font-size-base);
  }
  
  .intro-icon {
    width: 88px;
    height: 88px;
  }
  
  .intro-icon :deep(svg) {
    font-size: 2.8rem;
  }
  
  .card-icon-wrapper {
    width: 72px;
    height: 72px;
  }
  
  .card-icon {
    font-size: 2.2rem;
  }
  
  .tech-grid {
    grid-template-columns: 1fr;
  }
  
  .stat-number {
    font-size: 2rem;
  }
}

@media (max-width: 480px) {
  .about-page {
    padding: var(--spacing-6) var(--spacing-4);
  }
  
  .page-title {
    font-size: 1.8rem;
  }
  
  .page-subtitle {
    font-size: var(--font-size-sm);
  }
  
  .intro-content {
    padding: var(--spacing-3);
  }
  
  .intro-icon {
    width: 72px;
    height: 72px;
  }
  
  .intro-icon :deep(svg) {
    font-size: 2.2rem;
  }
  
  .card-content-wrapper {
    padding: var(--spacing-6) var(--spacing-5);
  }
  
  .card-icon-wrapper {
    width: 64px;
    height: 64px;
  }
  
  .card-icon {
    font-size: 2rem;
  }
}
</style>
