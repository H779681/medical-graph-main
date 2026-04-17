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
.gene-expression-page {
  min-height: 100vh;
  background: #ffffff;
  color: #213547;
  padding: 60px 40px;
  font-family: 'Inter', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.main-container {
  max-width: 1400px;
  margin: 0 auto;
}

/* 页面标题区域 */
.page-header {
  text-align: center;
  margin-bottom: 10px;
}

.page-title {
  font-size: 3rem;
  font-weight: 700;
  color: #597737;
  letter-spacing: 2px;
  margin: 0;
}

/* 介绍文本区域 */
.intro-section {
  margin-bottom: 60px;
  padding: 0 20px;
}

.intro-text {
  font-size: 1rem;
  line-height: 1.8;
  color: #213547;
  text-align: center;
  max-width: 1000px;
  margin: 0 auto;
}

/* 卡片样式 */
.section-card {
  margin-bottom: 32px;
  border-radius: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.section-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(89, 119, 55, 0.12);
}

:deep(.ant-card-head) {
  border-bottom: 2px solid #e8e8e8;
  padding: 0 24px;
  min-height: 64px;
}

:deep(.ant-card-head-title) {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  letter-spacing: 0.5px;
  padding: 16px 0;
}

:deep(.ant-card-body) {
  padding: 24px;
}

.section-body {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.section-description {
  color: #6b7280;
  line-height: 1.8;
  font-size: 0.95rem;
  margin: 0;
}

/* 表单样式 */
:deep(.ant-form-item-label > label) {
  font-size: 1rem;
  font-weight: 600;
  color: #597737;
}

:deep(.ant-select) {
  font-size: 1rem;
}

/* 图表容器 */
.chart-container {
  margin-top: 20px;
  text-align: center;
}

.expression-chart {
  width: 100%;
  max-width: 100%;
  border-radius: 18px;
  box-shadow: 0 8px 22px rgba(0, 0, 0, 0.08);
  transition: transform 0.3s ease;
}

.expression-chart:hover {
  transform: scale(1.01);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .gene-expression-page {
    padding: 40px 28px;
  }
  
  .section-card {
    padding: 28px;
  }
}

@media (max-width: 768px) {
  .gene-expression-page {
    padding: 30px 20px;
  }

  .page-title {
    font-size: 2.2rem;
  }
  
  .intro-section {
    margin-bottom: 40px;
  }
  
  .section-card {
    padding: 22px;
  }
}
</style>
