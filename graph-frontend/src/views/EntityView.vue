<template>
  <div class="entity-view">
    <!-- 页面标题区域 -->
    <div class="page-header">
      <h1 class="page-title">
        <SearchOutlined class="title-icon" />
        医疗实体识别
      </h1>
      <p class="page-subtitle">基于深度学习的医疗文本实体自动提取与分析</p>
    </div>

    <a-row :gutter="[24, 24]">
      <!-- 输入区域 -->
      <a-col :xs="24" :lg="12">
        <a-card class="input-card" :bordered="false">
          <template #title>
            <div class="card-title-wrapper">
              <EditOutlined class="card-icon" />
              <span>文本输入</span>
            </div>
          </template>
          
          <div class="input-section">
            <a-textarea
              v-model:value="inputText"
              placeholder="请输入医疗文本，例如：患者出现发热、咳嗽等症状，建议服用阿莫西林颗粒进行治疗..."
              :rows="10"
              class="custom-textarea"
              :maxlength="5000"
              show-count
            />
            
            <div class="action-buttons">
              <a-button
                type="primary"
                size="large"
                @click="recognizeEntities"
                :loading="loading"
                class="recognize-btn"
              >
                <ThunderboltOutlined /> 智能识别
              </a-button>
              <a-button size="large" @click="clearInput" class="clear-btn">
                <DeleteOutlined /> 清空
              </a-button>
            </div>
          </div>

          <!-- 示例文本 -->
          <div class="example-section">
            <p class="example-label">示例文本：</p>
            <p class="example-text" @click="useExample">
              "患者出现发热、咳嗽等症状，建议服用阿莫西林颗粒进行治疗，经诊断为肺炎。"
            </p>
          </div>
        </a-card>
      </a-col>

      <!-- 结果展示区域 -->
      <a-col :xs="24" :lg="12">
        <a-card class="result-card" :bordered="false">
          <template #title>
            <div class="card-title-wrapper">
              <AppstoreOutlined class="card-icon" />
              <span>识别结果</span>
              <a-badge :count="entities.length" class="result-badge" />
            </div>
          </template>

          <div v-if="entities.length > 0" class="results-container">
            <!-- 统计信息 -->
            <div class="stats-bar">
              <div class="stat-item" v-for="(count, type) in entityTypeStats" :key="type">
                <a-tag :color="getEntityTypeColor(type)" class="stat-tag">
                  {{ getEntityTypeName(type) }}: {{ count }}
                </a-tag>
              </div>
            </div>

            <!-- 实体列表 -->
            <a-list
              :data-source="entities"
              :grid="{ gutter: 16, column: 1 }"
              class="entity-list"
            >
              <template #renderItem="{ item }">
                <a-list-item class="entity-item">
                  <a-card class="entity-card" :bordered="false">
                    <div class="entity-header">
                      <h3 class="entity-name">{{ item.name }}</h3>
                      <a-tag :color="getEntityTypeColor(item.type)" class="entity-type-tag">
                        {{ getEntityTypeName(item.type) }}
                      </a-tag>
                    </div>
                    
                    <div v-if="item.info && Object.keys(item.info).length > 0" class="entity-info">
                      <div 
                        v-for="(value, key) in item.info" 
                        :key="key"
                        class="info-item"
                      >
                        <span class="info-label">{{ key }}:</span>
                        <span class="info-value">{{ value }}</span>
                      </div>
                    </div>
                  </a-card>
                </a-list-item>
              </template>
            </a-list>
          </div>

          <a-empty 
            v-else 
            description="暂无识别结果" 
            class="empty-state"
          >
            <template #image>
              <SearchOutlined style="font-size: 64px; color: var(--primary-color); opacity: 0.3;" />
            </template>
          </a-empty>
        </a-card>
      </a-col>
    </a-row>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { message } from 'ant-design-vue'
import axios from 'axios'
import { 
  SearchOutlined, 
  EditOutlined, 
  AppstoreOutlined,
  ThunderboltOutlined,
  DeleteOutlined
} from '@ant-design/icons-vue'

const inputText = ref('患者出现发热、咳嗽等症状，建议服用阿莫西林颗粒进行治疗，经诊断为肺炎。')
const entities = ref([])
const loading = ref(false)

// 实体类型统计
const entityTypeStats = computed(() => {
  const stats = {}
  entities.value.forEach(entity => {
    stats[entity.type] = (stats[entity.type] || 0) + 1
  })
  return stats
})

const recognizeEntities = async () => {
  if (!inputText.value.trim()) {
    message.warning('请输入文本内容')
    return
  }

  loading.value = true
  try {
    const response = await axios.post('/api/entity/recognize', {
      text: inputText.value
    })
    if (response.data.success) {
      entities.value = response.data.entities
      message.success(`成功识别 ${entities.value.length} 个实体`)
    } else {
      message.error(response.data.error || '识别失败')
    }
  } catch (error) {
    message.error('请求失败：' + error.message)
  } finally {
    loading.value = false
  }
}

const clearInput = () => {
  inputText.value = ''
  entities.value = []
  message.info('已清空')
}

const useExample = () => {
  inputText.value = '患者出现发热、咳嗽等症状，建议服用阿莫西林颗粒进行治疗，经诊断为肺炎。'
  message.info('已加载示例文本')
}

const getEntityTypeName = (type) => {
  const typeMap = {
    'Disease': '疾病',
    'Symptom': '症状',
    'Drug': '药物',
    'Food': '食物',
    'Check': '检查',
    'Department': '科室',
    'Producer': '生产商'
  }
  return typeMap[type] || type
}

const getEntityTypeColor = (type) => {
  // 优化：使用医疗主题色系，保持视觉一致性
  const colorMap = {
    'Disease': '#E57373',      // 柔和红色 - 疾病
    'Symptom': '#FFB74D',      // 柔和橙色 - 症状
    'Drug': '#66BB6A',         // 柔和绿色 - 药物
    'Food': '#4FC3F7',         // 柔和蓝色 - 食物
    'Check': '#9575CD',        // 柔和紫色 - 检查
    'Department': '#4DD0E1',   // 柔和青色 - 科室
    'Producer': '#F06292'      // 柔和粉色 - 生产商
  }
  return colorMap[type] || 'default'
}

</script>

<style scoped>
/* ==========================================================================
   实体识别页面 - 专业美化样式
   ========================================================================== */

.entity-view {
  min-height: 100vh;
  background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-primary) 100%);
  padding: var(--spacing-8) var(--spacing-6);
  position: relative;
  overflow: hidden;
}

/* 背景装饰 */
.entity-view::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -20%;
  width: 600px;
  height: 600px;
  background: radial-gradient(circle, rgba(42, 157, 143, 0.08) 0%, transparent 70%);
  border-radius: 50%;
  pointer-events: none;
}

.entity-view::after {
  content: '';
  position: absolute;
  bottom: -30%;
  left: -10%;
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, rgba(129, 199, 132, 0.06) 0%, transparent 70%);
  border-radius: 50%;
  pointer-events: none;
}

/* ==========================================================================
   页面标题区域
   ========================================================================== */

.page-header {
  text-align: center;
  margin-bottom: var(--spacing-10);
  animation: fadeInDown 0.6s ease-out;
}

.page-title {
  font-size: clamp(2rem, 4vw, 2.8rem);
  font-weight: var(--font-weight-extrabold);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0 0 var(--spacing-3) 0;
  letter-spacing: -0.5px;
  display: inline-flex;
  align-items: center;
  gap: var(--spacing-3);
}

.title-icon {
  font-size: 2.5rem;
  -webkit-text-fill-color: var(--primary-color);
}

.page-subtitle {
  font-size: var(--font-size-lg);
  color: var(--text-secondary);
  margin: 0;
  line-height: var(--line-height-relaxed);
  font-weight: var(--font-weight-normal);
}

/* ==========================================================================
   卡片通用样式
   ========================================================================== */

.input-card,
.result-card {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  background: var(--white);
  overflow: hidden;
  position: relative;
}

.input-card:hover,
.result-card:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-4px);
}

.input-card::before,
.result-card::before {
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

.input-card:hover::before,
.result-card:hover::before {
  transform: scaleX(1);
}

:deep(.ant-card-head) {
  border-bottom: 2px solid var(--primary-100);
  padding: 0 var(--spacing-6);
  min-height: 68px;
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--white) 100%);
}

.card-title-wrapper {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  letter-spacing: -0.3px;
}

.card-icon {
  font-size: 1.4rem;
  color: var(--primary-color);
}

.result-badge {
  margin-left: auto;
}

/* ==========================================================================
   输入区域样式
   ========================================================================== */

.input-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-5);
}

.custom-textarea {
  border-radius: var(--radius-lg);
  border: 2px solid var(--border-light);
  transition: all var(--transition-fast);
  font-size: var(--font-size-base);
  line-height: var(--line-height-relaxed);
}

.custom-textarea:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(42, 157, 143, 0.12);
}

.action-buttons {
  display: flex;
  gap: var(--spacing-3);
  flex-wrap: wrap;
}

.recognize-btn {
  flex: 1;
  min-width: 140px;
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-semibold);
  box-shadow: var(--shadow-primary);
  transition: all var(--transition-base);
}

.recognize-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(42, 157, 143, 0.3);
}

.clear-btn {
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-medium);
}

.example-section {
  margin-top: var(--spacing-5);
  padding: var(--spacing-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--primary-light);
}

.example-label {
  font-size: var(--font-size-sm);
  color: var(--text-tertiary);
  margin: 0 0 var(--spacing-2) 0;
  font-weight: var(--font-weight-medium);
}

.example-text {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin: 0;
  line-height: var(--line-height-relaxed);
  cursor: pointer;
  transition: all var(--transition-fast);
  padding: var(--spacing-2);
  border-radius: var(--radius-sm);
}

.example-text:hover {
  color: var(--primary-color);
  background: var(--primary-50);
}

/* ==========================================================================
   结果展示区域样式
   ========================================================================== */

.results-container {
  max-height: 700px;
  overflow-y: auto;
  padding-right: var(--spacing-2);
}

.results-container::-webkit-scrollbar {
  width: 6px;
}

.results-container::-webkit-scrollbar-track {
  background: var(--bg-secondary);
  border-radius: var(--radius-full);
}

.results-container::-webkit-scrollbar-thumb {
  background: var(--primary-light);
  border-radius: var(--radius-full);
}

.results-container::-webkit-scrollbar-thumb:hover {
  background: var(--primary-color);
}

/* 统计栏 */
.stats-bar {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-2);
  margin-bottom: var(--spacing-5);
  padding: var(--spacing-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-light);
}

.stat-item {
  display: inline-block;
}

.stat-tag {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--radius-full);
  transition: all var(--transition-fast);
}

.stat-tag:hover {
  transform: scale(1.05);
  box-shadow: var(--shadow-sm);
}

/* 实体列表 */
.entity-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.entity-item {
  padding: 0 !important;
}

.entity-card {
  border-radius: var(--radius-lg);
  background: var(--white);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
  position: relative;
  overflow: hidden;
}

.entity-card::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background: var(--primary-gradient);
  opacity: 0;
  transition: opacity var(--transition-fast);
}

.entity-card:hover {
  border-color: var(--primary-light);
  box-shadow: var(--shadow-md);
  transform: translateX(4px);
}

.entity-card:hover::before {
  opacity: 1;
}

.entity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-3);
  padding-bottom: var(--spacing-3);
  border-bottom: 1px solid var(--border-split);
}

.entity-name {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
  margin: 0;
  letter-spacing: -0.2px;
}

.entity-type-tag {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--radius-full);
}

.entity-info {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.info-item {
  display: flex;
  gap: var(--spacing-2);
  font-size: var(--font-size-sm);
  line-height: var(--line-height-relaxed);
}

.info-label {
  color: var(--text-tertiary);
  font-weight: var(--font-weight-medium);
  min-width: 80px;
  flex-shrink: 0;
}

.info-value {
  color: var(--text-secondary);
  font-weight: var(--font-weight-normal);
  word-break: break-word;
}

/* 空状态 */
.empty-state {
  padding: var(--spacing-12) 0;
}

/* ==========================================================================
   动画定义
   ========================================================================== */

@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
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

/* ==========================================================================
   响应式设计
   ========================================================================== */

@media (max-width: 768px) {
  .entity-view {
    padding: var(--spacing-5) var(--spacing-4);
  }

  .page-title {
    font-size: 2rem;
  }

  .action-buttons {
    flex-direction: column;
  }

  .recognize-btn,
  .clear-btn {
    width: 100%;
  }

  .stats-bar {
    justify-content: center;
  }
}
</style>
