<template>
  <div class="relation-view">
    <!-- 页面标题区域 -->
    <div class="page-header">
      <h1 class="page-title">
        <BranchesOutlined class="title-icon" />
        医疗关系抽取
      </h1>
      <p class="page-subtitle">智能提取医疗文本中的实体关系，构建知识图谱</p>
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
              placeholder="请输入包含医疗关系的文本，例如：感冒的症状包括咳嗽、流鼻涕和喉咙痛。感冒的常用药物有感冒灵和布洛芬..."
              :rows="10"
              class="custom-textarea"
              :maxlength="5000"
              show-count
            />
            
            <div class="action-buttons">
              <a-button
                type="primary"
                size="large"
                @click="extractRelations"
                :loading="loading"
                class="extract-btn"
              >
                <ThunderboltOutlined /> 智能抽取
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
              "感冒的症状包括咳嗽、流鼻涕和喉咙痛。感冒的常用药物有感冒灵和布洛芬，推荐药物有对乙酰氨基酚。"
            </p>
          </div>
        </a-card>
      </a-col>

      <!-- 结果展示区域 -->
      <a-col :xs="24" :lg="12">
        <a-card class="result-card" :bordered="false">
          <template #title>
            <div class="card-title-wrapper">
              <LinkOutlined class="card-icon" />
              <span>关系抽取结果</span>
              <a-badge :count="relations.length" class="result-badge" />
            </div>
          </template>

          <div v-if="relations.length > 0" class="results-container">
            <!-- 统计信息 -->
            <div class="stats-bar">
              <div class="stat-item">
                <a-tag color="blue" class="stat-tag">
                  <SwapOutlined /> 总关系数: {{ relations.length }}
                </a-tag>
              </div>
              <div class="stat-item" v-for="(count, type) in relationTypeStats" :key="type">
                <a-tag :color="getRelationTypeColor(type)" class="stat-tag">
                  {{ getRelationTypeName(type) }}: {{ count }}
                </a-tag>
              </div>
            </div>

            <!-- 关系列表 -->
            <a-list
              :data-source="relations"
              :grid="{ gutter: 16, column: 1 }"
              class="relation-list"
            >
              <template #renderItem="{ item }">
                <a-list-item class="relation-item">
                  <a-card class="relation-card" :bordered="false">
                    <!-- 关系主体 -->
                    <div class="relation-main">
                      <div class="entity-box source-entity">
                        <span class="entity-name">{{ item.source.name }}</span>
                        <a-tag :color="getEntityTypeColor(item.source.type)" size="small" class="entity-type">
                          {{ getEntityTypeName(item.source.type) }}
                        </a-tag>
                      </div>
                      
                      <div class="relation-arrow">
                        <ArrowRightOutlined />
                        <a-tag :color="getRelationTypeColor(item.type)" class="relation-type-tag">
                          {{ getRelationTypeName(item.type) }}
                        </a-tag>
                        <ArrowRightOutlined />
                      </div>
                      
                      <div class="entity-box target-entity">
                        <span class="entity-name">{{ item.target.name }}</span>
                        <a-tag :color="getEntityTypeColor(item.target.type)" size="small" class="entity-type">
                          {{ getEntityTypeName(item.target.type) }}
                        </a-tag>
                      </div>
                    </div>

                    <!-- 关系属性 -->
                    <div v-if="item.properties && Object.keys(item.properties).length > 0" class="relation-properties">
                      <a-divider style="margin: var(--spacing-3) 0" />
                      <div 
                        v-for="(value, key) in item.properties" 
                        :key="key"
                        class="property-item"
                      >
                        <span class="property-label">{{ key }}:</span>
                        <span class="property-value">{{ value }}</span>
                      </div>
                    </div>
                  </a-card>
                </a-list-item>
              </template>
            </a-list>
          </div>

          <a-empty 
            v-else 
            description="暂无关系抽取结果" 
            class="empty-state"
          >
            <template #image>
              <BranchesOutlined style="font-size: 64px; color: var(--primary-color); opacity: 0.3;" />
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
  BranchesOutlined,
  EditOutlined, 
  LinkOutlined,
  ThunderboltOutlined,
  DeleteOutlined,
  ArrowRightOutlined,
  SwapOutlined
} from '@ant-design/icons-vue'
import { getEntityTypeName, getEntityTypeColor } from '../config/entityConfig'
import { getRelationTypeName, getRelationTypeColor } from '../config/relationConfig'

const inputText = ref('感冒的症状包括咳嗽、流鼻涕和喉咙痛。感冒的常用药物有感冒灵和布洛芬，推荐药物有对乙酰氨基酚。高血压的症状包括头晕和疲劳，常用药物有美托洛尔。糖尿病的症状包括多食，常用药物有胰岛素。关节炎的症状包括关节肿胀，推荐药物有福莫特罗。冠心病症状有心悸，常用药物有阿奇霉素。')
const relations = ref([])
const loading = ref(false)

// 关系类型统计
const relationTypeStats = computed(() => {
  const stats = {}
  relations.value.forEach(relation => {
    stats[relation.type] = (stats[relation.type] || 0) + 1
  })
  return stats
})

const extractRelations = async () => {
  if (!inputText.value.trim()) {
    message.warning('请输入文本内容')
    return
  }

  loading.value = true
  try {
    const response = await axios.post('/api/relation/extract', {
      text: inputText.value
    })
    if (response.data.success) {
      // 对关系进行去重处理，使用(source.name, type, target.name)作为唯一标识
      const uniqueRelationsMap = new Map()
      response.data.relations.forEach(relation => {
        const key = `${relation.source.name}-${relation.type}-${relation.target.name}`
        if (!uniqueRelationsMap.has(key)) {
          uniqueRelationsMap.set(key, relation)
        }
      })
      
      // 将Map转换为数组
      relations.value = Array.from(uniqueRelationsMap.values())
      message.success(`成功抽取 ${relations.value.length} 个关系`)
    } else {
      message.error(response.data.error || '关系抽取失败')
    }
  } catch (error) {
    message.error('请求失败：' + error.message)
  } finally {
    loading.value = false
  }
}

const clearInput = () => {
  inputText.value = ''
  relations.value = []
  message.info('已清空')
}

const useExample = () => {
  inputText.value = '感冒的症状包括咳嗽、流鼻涕和喉咙痛。感冒的常用药物有感冒灵和布洛芬，推荐药物有对乙酰氨基酚。高血压的症状包括头晕和疲劳，常用药物有美托洛尔。糖尿病的症状包括多食，常用药物有胰岛素。关节炎的症状包括关节肿胀，推荐药物有福莫特罗。冠心病症状有心悸，常用药物有阿奇霉素。'
  message.info('已加载示例文本')
}
</script>

<style scoped>
/* ==========================================================================
   关系抽取页面 - 专业美化样式
   ========================================================================== */

.relation-view {
  min-height: 100vh;
  background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-primary) 100%);
  padding: var(--spacing-8) var(--spacing-6);
  position: relative;
  overflow: hidden;
}

/* 背景装饰 */
.relation-view::before {
  content: '';
  position: absolute;
  top: -40%;
  left: -15%;
  width: 550px;
  height: 550px;
  background: radial-gradient(circle, rgba(42, 157, 143, 0.08) 0%, transparent 70%);
  border-radius: 50%;
  pointer-events: none;
}

.relation-view::after {
  content: '';
  position: absolute;
  bottom: -35%;
  right: -15%;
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
  background: var(--accent-gradient);
  transform: scaleX(0);
  transition: transform var(--transition-base);
}

.input-card:hover::before,
.result-card:hover::before {
  transform: scaleX(1);
}

:deep(.ant-card-head) {
  border-bottom: 2px solid var(--accent-100);
  padding: 0 var(--spacing-6);
  min-height: 68px;
  background: linear-gradient(135deg, var(--accent-50) 0%, var(--white) 100%);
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
  color: var(--accent-color);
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
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px rgba(129, 199, 132, 0.12);
}

.action-buttons {
  display: flex;
  gap: var(--spacing-3);
  flex-wrap: wrap;
}

.extract-btn {
  flex: 1;
  min-width: 140px;
  background: var(--accent-gradient);
  border: none;
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-semibold);
  box-shadow: var(--shadow-accent);
  transition: all var(--transition-base);
}

.extract-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(129, 199, 132, 0.3);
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
  border-left: 3px solid var(--accent-light);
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
  color: var(--accent-color);
  background: var(--accent-50);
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
  background: var(--accent-light);
  border-radius: var(--radius-full);
}

.results-container::-webkit-scrollbar-thumb:hover {
  background: var(--accent-color);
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
  display: inline-flex;
  align-items: center;
  gap: var(--spacing-1);
}

.stat-tag:hover {
  transform: scale(1.05);
  box-shadow: var(--shadow-sm);
}

/* 关系列表 */
.relation-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.relation-item {
  padding: 0 !important;
}

.relation-card {
  border-radius: var(--radius-lg);
  background: var(--white);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
  position: relative;
  overflow: hidden;
}

.relation-card::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background: var(--accent-gradient);
  opacity: 0;
  transition: opacity var(--transition-fast);
}

.relation-card:hover {
  border-color: var(--accent-light);
  box-shadow: var(--shadow-md);
  transform: translateX(4px);
}

.relation-card:hover::before {
  opacity: 1;
}

/* 关系主体 */
.relation-main {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--spacing-3);
  flex-wrap: wrap;
}

.entity-box {
  flex: 1;
  min-width: 120px;
  padding: var(--spacing-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  border: 2px solid var(--border-light);
  transition: all var(--transition-fast);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-2);
}

.entity-box:hover {
  border-color: var(--primary-light);
  background: var(--primary-50);
}

.entity-name {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
  text-align: center;
  word-break: break-word;
}

.entity-type {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
}

.relation-arrow {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  color: var(--text-tertiary);
  font-size: var(--font-size-lg);
}

.relation-type-tag {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--radius-full);
  white-space: nowrap;
}

/* 关系属性 */
.relation-properties {
  margin-top: var(--spacing-3);
}

.property-item {
  display: flex;
  gap: var(--spacing-2);
  font-size: var(--font-size-sm);
  line-height: var(--line-height-relaxed);
  padding: var(--spacing-1) 0;
}

.property-label {
  color: var(--text-tertiary);
  font-weight: var(--font-weight-medium);
  min-width: 100px;
  flex-shrink: 0;
}

.property-value {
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
  .relation-view {
    padding: var(--spacing-5) var(--spacing-4);
  }

  .page-title {
    font-size: 2rem;
  }

  .relation-main {
    flex-direction: column;
  }

  .relation-arrow {
    transform: rotate(90deg);
  }

  .action-buttons {
    flex-direction: column;
  }

  .extract-btn,
  .clear-btn {
    width: 100%;
  }

  .stats-bar {
    justify-content: center;
  }
}
</style>
