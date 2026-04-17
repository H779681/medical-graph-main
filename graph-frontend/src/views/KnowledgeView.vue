<template>
  <div class="knowledge-view">
    <a-row :gutter="16">
      <a-col :span="24">
        <a-card title="知识图谱更新" :bordered="false">
          <a-tabs v-model:activeKey="activeTab">
            <a-tab-pane key="entity" tab="实体管理">
              <a-card title="实体列表" :bordered="false">
                <a-input-search
                  v-model:value="entitySearchText"
                  placeholder="搜索实体..."
                  style="margin-bottom: 16px"
                  @search="searchEntities"
                />
                <a-list
                  :data-source="entities"
                  :loading="entityLoading"
                  :pagination="{
                    current: entityPagination.current,
                    pageSize: entityPagination.pageSize,
                    total: entityPagination.total,
                    showSizeChanger: true,
                    showQuickJumper: true,
                    showTotal: (total) => `共 ${total} 条`,
                    onChange: handleEntityPageChange,
                    onShowSizeChange: handleEntityPageChange
                  }"
                >
                  <template #renderItem="{ item }">
                    <a-list-item>
                      <a-card hoverable @click="selectEntity(item)" style="width: 100%">
                        <template #title>
                          {{ item.name }}
                          <a-tag :color="getEntityTypeColor(item.type)">
                            {{ item.type }}
                          </a-tag>
                        </template>
                      </a-card>
                    </a-list-item>
                  </template>
                </a-list>
              </a-card>
            </a-tab-pane>
            <a-tab-pane key="relation" tab="关系管理">
              <a-card title="关系列表" :bordered="false">
                <a-input-search
                  v-model:value="relationSearchText"
                  placeholder="搜索关系..."
                  style="margin-bottom: 16px"
                  @search="searchRelations"
                />
                <a-list
                  :data-source="relations"
                  :loading="relationLoading"
                  :pagination="{
                    current: relationPagination.current,
                    pageSize: relationPagination.pageSize,
                    total: relationPagination.total,
                    showSizeChanger: true,
                    showQuickJumper: true,
                    showTotal: (total) => `共 ${total} 条`,
                    onChange: handleRelationPageChange,
                    onShowSizeChange: handleRelationPageChange
                  }"
                >
                  <template #renderItem="{ item }">
                    <a-list-item>
                      <a-card hoverable @click="selectRelation(item)" style="width: 100%">
                        <template #title>
                          {{ item.source.name }}
                          <a-tag :color="getRelationTypeColor(item.type)" style="margin: 0 8px">
                            {{ item.type }}
                          </a-tag>
                          {{ item.target.name }}
                        </template>
                      </a-card>
                    </a-list-item>
                  </template>
                </a-list>
              </a-card>
            </a-tab-pane>
          </a-tabs>
        </a-card>
      </a-col>
    </a-row>

    <!-- 实体详情弹窗 -->
    <a-modal
      v-model:visible="entityModalVisible"
      title="实体详情"
      width="800px"
      @ok="updateEntity"
      @cancel="entityModalVisible = false"
    >
      <template v-if="selectedEntity">
        <a-form
          :model="selectedEntity"
          :label-col="{ span: 4 }"
          :wrapper-col="{ span: 20 }"
        >
          <a-form-item label="名称">
            <a-input v-model:value="selectedEntity.name" />
          </a-form-item>
          <a-form-item label="类型">
            <a-select v-model:value="selectedEntity.type">
              <a-select-option value="Disease">疾病</a-select-option>
              <a-select-option value="Symptom">症状</a-select-option>
              <a-select-option value="Drug">药品</a-select-option>
              <a-select-option value="Food">食物</a-select-option>
              <a-select-option value="Check">检查</a-select-option>
              <a-select-option value="Department">科室</a-select-option>
              <a-select-option value="Producer">生产商</a-select-option>
            </a-select>
          </a-form-item>
          <a-form-item label="属性">
            <a-button type="primary" @click="addEntityProperty" style="margin-bottom: 16px">
              添加属性
            </a-button>
            <div v-for="(value, key) in selectedEntity.properties" :key="key" style="margin-bottom: 8px">
              <a-row :gutter="8">
                <a-col :span="10">
                  <a-input v-model:value="selectedEntity.properties[key]" placeholder="属性值" />
                </a-col>
                <a-col :span="4">
                  <a-button type="link" danger @click="removeEntityProperty(key)">
                    删除
                  </a-button>
                </a-col>
              </a-row>
            </div>
          </a-form-item>
        </a-form>
      </template>
    </a-modal>

    <!-- 关系详情弹窗 -->
    <a-modal
      v-model:visible="relationModalVisible"
      title="关系详情"
      width="800px"
      @ok="updateRelation"
      @cancel="relationModalVisible = false"
    >
      <template v-if="selectedRelation">
        <a-form
          :model="selectedRelation"
          :label-col="{ span: 4 }"
          :wrapper-col="{ span: 20 }"
        >
          <a-form-item label="关系类型">
            <a-select 
              v-model:value="selectedRelation.type"
              :options="relationTypeOptions"
              @change="handleRelationTypeChange"
            />
          </a-form-item>
          <a-form-item label="源实体">
            <a-select
              v-model:value="selectedRelation.source"
              :options="sourceEntityOptions"
              :loading="entityLoading"
              placeholder="请先选择关系类型"
            />
          </a-form-item>
          <a-form-item label="目标实体">
            <a-select
              v-model:value="selectedRelation.target"
              :options="targetEntityOptions"
              :loading="entityLoading"
              placeholder="请先选择关系类型"
            />
          </a-form-item>
          <a-form-item label="属性">
            <a-button type="primary" @click="addRelationProperty" style="margin-bottom: 16px">
              添加属性
            </a-button>
            <div v-for="(value, key) in selectedRelation.properties" :key="key" style="margin-bottom: 8px">
              <a-row :gutter="8">
                <a-col :span="10">
                  <a-input v-model:value="selectedRelation.properties[key]" placeholder="属性值" />
                </a-col>
                <a-col :span="4">
                  <a-button type="link" danger @click="removeRelationProperty(key)">
                    删除
                  </a-button>
                </a-col>
              </a-row>
            </div>
          </a-form-item>
        </a-form>
      </template>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import axios from 'axios'
import { 
  getRelationTypeName, 
  getRelationTypeColor, 
  relationTypeOptions
} from '../config/relationConfig'
import {
  getEntityTypeName,
  getEntityTypeColor,
  getRelationSourceTypes,
  getRelationTargetTypes,
  entityTypes
} from '../config/entityConfig'

// 状态变量
const activeTab = ref('entity')
const entitySearchText = ref('')
const relationSearchText = ref('')
const entities = ref([])
const relations = ref([])
const selectedEntity = ref(null)
const selectedRelation = ref(null)
const entityLoading = ref(false)
const relationLoading = ref(false)
const entityModalVisible = ref(false)
const relationModalVisible = ref(false)

// 分页配置
const entityPagination = ref({
  current: 1,
  pageSize: 10,
  total: 0
})

const relationPagination = ref({
  current: 1,
  pageSize: 10,
  total: 0
})

// 实体选项
const entityOptions = computed(() => {
  return entities.value.map(entity => ({
    label: `${entity.name} (${getEntityTypeName(entity.type)})`,
    value: entity.id
  }))
})

// 根据关系类型获取源实体选项
const sourceEntityOptions = computed(() => {
  if (!selectedRelation.value?.type) return []
  
  const allowedTypes = getRelationSourceTypes(selectedRelation.value.type)
  return entities.value
    .filter(entity => allowedTypes.includes(entity.type))
    .map(entity => ({
      label: `${entity.name} (${getEntityTypeName(entity.type)})`,
      value: entity.id
    }))
})

// 根据关系类型获取目标实体选项
const targetEntityOptions = computed(() => {
  if (!selectedRelation.value?.type) return []
  
  const allowedTypes = getRelationTargetTypes(selectedRelation.value.type)
  return entities.value
    .filter(entity => allowedTypes.includes(entity.type))
    .map(entity => ({
      label: `${entity.name} (${getEntityTypeName(entity.type)})`,
      value: entity.id
    }))
})

// 实体类型选项
const entityTypeOptions = computed(() => {
  return Object.entries(entityTypes).map(([value, config]) => ({
    label: config.name,
    value: value
  }))
})

// 获取所有实体（不分页）
const fetchAllEntities = async () => {
  try {
    const response = await axios.get('/api/entity/list', {
      params: {
        page: 1,
        pageSize: 10000, // 设置一个足够大的数来获取所有实体
        search: ''
      }
    })
    if (response.data.success) {
      entities.value = response.data.entities
    }
  } catch (error) {
    message.error('获取实体列表失败：' + error.message)
  }
}

// 监听关系类型变化
const handleRelationTypeChange = (type) => {
  // 清空源实体和目标实体的选择
  if (selectedRelation.value) {
    selectedRelation.value.source = undefined
    selectedRelation.value.target = undefined
  }
}

// 实体相关方法
const searchEntities = async () => {
  entityLoading.value = true
  try {
    const response = await axios.get('/api/entity/list', {
      params: {
        page: entityPagination.value.current,
        pageSize: entityPagination.value.pageSize,
        search: entitySearchText.value
      }
    })
    if (response.data.success) {
      entities.value = response.data.entities
      entityPagination.value.total = response.data.total
    }
  } catch (error) {
    message.error('获取实体列表失败：' + error.message)
  } finally {
    entityLoading.value = false
  }
}

const handleEntityPageChange = (page, pageSize) => {
  entityPagination.value.current = page
  entityPagination.value.pageSize = pageSize
  searchEntities()
}

const selectEntity = (entity) => {
  selectedEntity.value = { ...entity }
  entityModalVisible.value = true
}

const addEntityProperty = () => {
  if (!selectedEntity.value.properties) {
    selectedEntity.value.properties = {}
  }
  const key = `property_${Object.keys(selectedEntity.value.properties).length + 1}`
  selectedEntity.value.properties[key] = ''
}

const removeEntityProperty = (key) => {
  delete selectedEntity.value.properties[key]
}

const updateEntity = async () => {
  try {
    const response = await axios.put(`/api/entity/${selectedEntity.value.id}`, selectedEntity.value)
    if (response.data.success) {
      message.success('更新成功')
      entityModalVisible.value = false
      searchEntities()
    }
  } catch (error) {
    message.error('更新失败：' + error.message)
  }
}

// 关系相关方法
const searchRelations = async () => {
  relationLoading.value = true
  try {
    const response = await axios.get('/api/relation/list', {
      params: {
        page: relationPagination.value.current,
        pageSize: relationPagination.value.pageSize,
        search: relationSearchText.value
      }
    })
    if (response.data.success) {
      relations.value = response.data.relations
      relationPagination.value.total = response.data.total
    }
  } catch (error) {
    message.error('获取关系列表失败：' + error.message)
  } finally {
    relationLoading.value = false
  }
}

const handleRelationPageChange = (page, pageSize) => {
  relationPagination.value.current = page
  relationPagination.value.pageSize = pageSize
  searchRelations()
}

const selectRelation = (relation) => {
  selectedRelation.value = { ...relation }
  relationModalVisible.value = true
}

const addRelationProperty = () => {
  if (!selectedRelation.value.properties) {
    selectedRelation.value.properties = {}
  }
  const key = `property_${Object.keys(selectedRelation.value.properties).length + 1}`
  selectedRelation.value.properties[key] = ''
}

const removeRelationProperty = (key) => {
  delete selectedRelation.value.properties[key]
}

const updateRelation = async () => {
  try {
    const response = await axios.put(`/api/relation/${selectedRelation.value.id}`, selectedRelation.value)
    if (response.data.success) {
      message.success('更新成功')
      relationModalVisible.value = false
      searchRelations()
    }
  } catch (error) {
    message.error('更新失败：' + error.message)
  }
}

// 初始化
onMounted(() => {
  searchEntities()
  searchRelations()
  fetchAllEntities() // 获取所有实体用于关系选择
})
</script>

<style scoped>
/* ==========================================================================
   知识图谱更新页面 - 专业美化样式
   ========================================================================== */

.knowledge-view {
  min-height: 100vh;
  background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-primary) 100%);
  padding: var(--spacing-8) var(--spacing-6);
  position: relative;
}

/* 背景装饰 */
.knowledge-view::before {
  content: '';
  position: absolute;
  top: -30%;
  right: -10%;
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, rgba(42, 157, 143, 0.06) 0%, transparent 70%);
  border-radius: 50%;
  pointer-events: none;
}

/* 主卡片样式 */
:deep(.ant-card) {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  background: var(--white);
  overflow: hidden;
}

:deep(.ant-card:hover) {
  box-shadow: var(--shadow-lg);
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
}

:deep(.ant-card-body) {
  padding: var(--spacing-6);
}

/* Tabs样式优化 */
:deep(.ant-tabs-nav) {
  margin-bottom: var(--spacing-6);
}

:deep(.ant-tabs-tab) {
  padding: var(--spacing-3) var(--spacing-5);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--text-secondary);
  transition: all var(--transition-fast);
  border-radius: var(--radius-md) var(--radius-md) 0 0;
}

:deep(.ant-tabs-tab:hover) {
  color: var(--primary-color);
  background: var(--primary-50);
}

:deep(.ant-tabs-tab-active .ant-tabs-tab-btn) {
  color: var(--primary-color);
  font-weight: var(--font-weight-semibold);
}

:deep(.ant-tabs-ink-bar) {
  background: var(--primary-gradient);
  height: 3px;
}

/* 搜索框样式 */
:deep(.ant-input-search) {
  margin-bottom: var(--spacing-5);
}

:deep(.ant-input-affix-wrapper) {
  border-radius: var(--radius-lg);
  border: 2px solid var(--border-light);
  transition: all var(--transition-fast);
}

:deep(.ant-input-affix-wrapper:focus),
:deep(.ant-input-affix-wrapper-focused) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(42, 157, 143, 0.12);
}

:deep(.ant-input-search-button) {
  background: var(--primary-gradient);
  border: none;
  border-radius: 0 var(--radius-lg) var(--radius-lg) 0;
}

/* 列表项卡片 */
:deep(.ant-list-item) {
  padding: var(--spacing-2) 0;
}

:deep(.ant-card-hoverable) {
  cursor: pointer;
  transition: all var(--transition-base);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-light);
}

:deep(.ant-card-hoverable:hover) {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
  border-color: var(--primary-light);
}

:deep(.ant-card-hoverable .ant-card-head) {
  min-height: 56px;
  padding: 0 var(--spacing-4);
  background: var(--white);
  border-bottom: 1px solid var(--border-split);
}

:deep(.ant-card-hoverable .ant-card-head-title) {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

/* 标签样式 */
:deep(.ant-tag) {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--radius-full);
  transition: all var(--transition-fast);
}

:deep(.ant-tag):hover {
  transform: scale(1.05);
  box-shadow: var(--shadow-sm);
}

/* 分页样式 */
:deep(.ant-pagination) {
  margin-top: var(--spacing-5);
  text-align: center;
}

:deep(.ant-pagination-item) {
  border-radius: var(--radius-md);
  border: 1px solid var(--border-light);
  transition: all var(--transition-fast);
}

:deep(.ant-pagination-item:hover) {
  border-color: var(--primary-color);
}

:deep(.ant-pagination-item-active) {
  background: var(--primary-gradient);
  border-color: transparent;
}

:deep(.ant-pagination-item-active a) {
  color: var(--white);
}

/* 模态框样式 */
:deep(.ant-modal-content) {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-2xl);
}

:deep(.ant-modal-header) {
  border-radius: var(--radius-xl) var(--radius-xl) 0 0;
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--white) 100%);
  border-bottom: 2px solid var(--primary-100);
}

:deep(.ant-modal-title) {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
}

:deep(.ant-modal-body) {
  padding: var(--spacing-6);
}

:deep(.ant-modal-footer) {
  border-top: 1px solid var(--border-split);
  padding: var(--spacing-4) var(--spacing-6);
}

/* 表单样式 */
:deep(.ant-form-item-label > label) {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--primary-color);
}

:deep(.ant-input),
:deep(.ant-select-selector) {
  border-radius: var(--radius-md);
  border: 2px solid var(--border-light);
  transition: all var(--transition-fast);
}

:deep(.ant-input:focus),
:deep(.ant-input-focused),
:deep(.ant-select-focused .ant-select-selector) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(42, 157, 143, 0.12);
}

:deep(.ant-select) {
  width: 100%;
}

/* 按钮样式 */
:deep(.ant-btn-primary) {
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-md);
  font-weight: var(--font-weight-semibold);
  box-shadow: var(--shadow-primary);
  transition: all var(--transition-base);
}

:deep(.ant-btn-primary:hover) {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(42, 157, 143, 0.3);
}

:deep(.ant-btn-link) {
  color: var(--error);
  font-weight: var(--font-weight-medium);
}

:deep(.ant-btn-link:hover) {
  color: var(--error-dark);
}

/* 属性行样式 */
:deep(.ant-row) {
  margin-bottom: var(--spacing-2);
  padding: var(--spacing-2);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  transition: all var(--transition-fast);
}

:deep(.ant-row:hover) {
  background: var(--primary-50);
}

/* 加载状态 */
:deep(.ant-spin-nested-loading) {
  min-height: 200px;
}

:deep(.ant-spin-dot-item) {
  background: var(--primary-color);
}

/* ==========================================================================
   响应式设计
   ========================================================================== */

@media (max-width: 768px) {
  .knowledge-view {
    padding: var(--spacing-5) var(--spacing-4);
  }

  :deep(.ant-card-body) {
    padding: var(--spacing-4);
  }

  :deep(.ant-modal) {
    max-width: 95vw;
  }
}
</style>