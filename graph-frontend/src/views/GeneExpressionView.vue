<template>
  <div class="gene-expression-page">
    <div class="main-container">
      <!-- 页面标题区域 -->
      <div class="page-header">
        <h1 class="page-title">基因表达量分析</h1>
      </div>

      <!-- 介绍文本区域 -->
      <div class="intro-section">
        <p class="intro-text">
          根据正常人和癌症病人的 RNA 数据，分析基因在病人里的表达量。<br />
          例如：鼻咽癌原发性肿瘤与非癌性鼻咽组织之间的差异表达基因。
        </p>
      </div>

      <!-- 基因选择卡片 -->
      <a-card class="section-card">
        <template #title>
          <span><SelectOutlined /> 选择基因</span>
        </template>
        <div class="section-body">
          <p class="section-description">请选择待分析的基因，然后查看该基因在不同样本中的表达量对比结果。</p>
          <a-form-item label="选择你想要分析的基因名称：">
            <a-select 
              v-model:value="selectedGene" 
              style="width: 100%"
              size="large"
              placeholder="请选择基因"
            >
              <a-select-option value="KAT7">KAT7</a-select-option>
              <a-select-option value="ZC3HAV1">ZC3HAV1</a-select-option>
              <a-select-option value="CHN2">CHN2</a-select-option>
              <a-select-option value="NFKBIZ">NFKBIZ</a-select-option>
            </a-select>
          </a-form-item>
        </div>
      </a-card>

      <!-- 基因表达量对比图表卡片 -->
      <a-card class="section-card chart-card">
        <template #title>
          <span><BarChartOutlined /> 基因表达量对比图表</span>
        </template>
        <div class="section-body">
          <p class="section-description">根据所选基因展示表达量差异图，便于快速比较正常组织与癌症样本之间的变化。</p>
          <div class="chart-container">
            <img 
              v-if="currentImage" 
              :src="currentImage" 
              :alt="`${selectedGene}基因表达量对比图`"
              class="expression-chart"
            />
            <a-empty 
              v-else 
              description="未找到对应的基因表达量对比图"
              :image-style="{ height: '60px' }"
            />
          </div>
        </div>
      </a-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { SelectOutlined, BarChartOutlined } from '@ant-design/icons-vue'

// 选中的基因
const selectedGene = ref('KAT7')

// 基因表达图像映射
const geneImageMap = {
  'KAT7': '/gene-expression/Expression of KAT7.webp',
  'ZC3HAV1': '/gene-expression/Expression of ZC3HAV1.webp',
  'CHN2': '/gene-expression/Expression of CHN2.webp',
  'NFKBIZ': '/gene-expression/Expression of NFKBIZ.webp'
}

// 当前显示的图像
const currentImage = computed(() => {
  return geneImageMap[selectedGene.value] || null
})

// 监听基因选择变化
watch(selectedGene, (newGene) => {
  console.log(`切换到基因: ${newGene}`)
})
</script>

<style scoped>
/**
 * ================================================================================
 * GeneExpressionView.vue - 基因表达量分析页面优化（自然和谐版）
 * ================================================================================
 */

.gene-expression-page {
  min-height: 100vh;
  background: linear-gradient(180deg, var(--bg-secondary) 0%, var(--white) 100%);
  color: var(--text-primary);
  padding: var(--spacing-12) var(--spacing-8);
  font-family: var(--font-family-sans);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.main-container {
  max-width: 1400px;
  margin: 0 auto;
  animation: fadeInUp 0.6s ease-out;
}

/* 页面标题区域 - 应用渐变文字效果 */
.page-header {
  text-align: center;
  margin-bottom: var(--spacing-3);
}

.page-title {
  font-size: clamp(2.2rem, 5vw, 3.2rem);
  font-weight: var(--font-weight-extrabold);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.5px;
  margin: 0;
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

/* 介绍文本区域 - 优化行高和间距 */
.intro-section {
  margin-bottom: var(--spacing-12);
  padding: 0 var(--spacing-5);
  animation: fadeIn 0.8s ease-out 0.2s both;
}

.intro-text {
  font-size: var(--font-size-base);
  line-height: var(--line-height-relaxed);
  color: var(--text-secondary);
  text-align: center;
  max-width: 900px;
  margin: 0 auto;
}

/* 卡片样式 - 增强悬停效果和边框 */
.section-card {
  margin-bottom: var(--spacing-8);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  border: 1px solid var(--border-light);
  background: var(--white);
  overflow: hidden;
  position: relative;
}

.section-card::before {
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

.section-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

.section-card:hover::before {
  transform: scaleX(1);
}

:deep(.ant-card-head) {
  border-bottom: 2px solid var(--primary-100);
  padding: 0 var(--spacing-6);
  min-height: 68px;
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--white) 100%);
}

:deep(.ant-card-head-title) {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  letter-spacing: -0.3px;
  padding: var(--spacing-4) 0;
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

:deep(.ant-card-head-title .anticon) {
  color: var(--primary-color);
  font-size: 1.4rem;
}

:deep(.ant-card-body) {
  padding: var(--spacing-6);
}

.section-body {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-5);
}

.section-description {
  color: var(--text-secondary);
  line-height: var(--line-height-relaxed);
  font-size: var(--font-size-sm);
  margin: 0;
  padding: var(--spacing-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--primary-light);
}

/* 表单样式 - 优化选择器样式 */
:deep(.ant-form-item-label > label) {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--primary-color);
}

:deep(.ant-select) {
  font-size: var(--font-size-base);
  border-radius: var(--radius-lg);
  transition: all var(--transition-fast);
}

:deep(.ant-select:hover) {
  border-color: var(--primary-light);
}

:deep(.ant-select-focused .ant-select-selector) {
  border-color: var(--primary-color) !important;
  box-shadow: 0 0 0 3px rgba(89, 119, 55, 0.12) !important;
}

:deep(.ant-select-selector) {
  border-radius: var(--radius-lg) !important;
  padding: var(--spacing-3) var(--spacing-4) !important;
  min-height: 48px !important;
  display: flex;
  align-items: center;
}

/* 图表容器 - 增强阴影和悬停效果 */
.chart-container {
  margin-top: var(--spacing-5);
  text-align: center;
  padding: var(--spacing-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-light);
}

.expression-chart {
  width: 100%;
  max-width: 100%;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  border: 2px solid transparent;
}

.expression-chart:hover {
  transform: scale(1.015);
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

/* 空状态优化 */
:deep(.ant-empty) {
  padding: var(--spacing-8) 0;
}

:deep(.ant-empty-description) {
  color: var(--text-tertiary);
  font-size: var(--font-size-sm);
}

/* 响应式设计 - 优化移动端体验 */
@media (max-width: 1024px) {
  .gene-expression-page {
    padding: var(--spacing-10) var(--spacing-7);
  }
  
  :deep(.ant-card-body) {
    padding: var(--spacing-5);
  }
}

@media (max-width: 768px) {
  .gene-expression-page {
    padding: var(--spacing-8) var(--spacing-5);
  }

  .page-title {
    font-size: 2.2rem;
  }
  
  .intro-section {
    margin-bottom: var(--spacing-8);
  }
  
  :deep(.ant-card-body) {
    padding: var(--spacing-4);
  }
  
  .chart-container {
    padding: var(--spacing-3);
  }
}

@media (max-width: 480px) {
  .gene-expression-page {
    padding: var(--spacing-6) var(--spacing-4);
  }
  
  .page-title {
    font-size: 1.8rem;
  }
  
  .intro-text {
    font-size: var(--font-size-sm);
  }
  
  :deep(.ant-card-head) {
    padding: 0 var(--spacing-4);
    min-height: 56px;
  }
  
  :deep(.ant-card-head-title) {
    font-size: var(--font-size-lg);
  }
}
</style>
