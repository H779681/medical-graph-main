<template>
  <div class="node-detail" v-if="node">
    <a-card 
      :title="node.name" 
      :bordered="false"
      class="detail-card"
    >
      <template #extra>
        <a-tag :color="getEntityTypeColor(node.type)">
          {{ getEntityTypeName(node.type) }}
        </a-tag>
      </template>
      
      <!-- 基本信息 -->
      <a-descriptions :column="1" bordered>
        <a-descriptions-item label="ID">
          {{ node.id }}
        </a-descriptions-item>
        <a-descriptions-item label="类型">
          {{ getEntityTypeName(node.type) }}
        </a-descriptions-item>
      </a-descriptions>

      <!-- 属性信息 -->
      <template v-if="node.properties && Object.keys(node.properties).length > 0">
        <div class="section-title">属性信息</div>
        <a-descriptions :column="1" bordered>
          <a-descriptions-item 
            v-for="(value, key) in node.properties" 
            :key="key" 
            :label="key"
          >
            {{ value }}
          </a-descriptions-item>
        </a-descriptions>
      </template>

      <!-- 关系信息 -->
      <template v-if="relations && (relations.incoming.length > 0 || relations.outgoing.length > 0)">
        <div class="section-title">关系信息</div>
        
        <!-- 入边关系 -->
        <template v-if="relations.incoming.length > 0">
          <div class="relation-group">
            <div class="relation-title">入边关系</div>
            <a-list size="small" :data-source="relations.incoming">
              <template #renderItem="{ item }">
                <a-list-item>
                  <span>{{ item.source.name }}</span>
                  <a-tag :color="getRelationTypeColor(item.type)" style="margin: 0 8px">
                    {{ getRelationTypeName(item.type) }}
                  </a-tag>
                  <span>{{ item.target.name }}</span>
                </a-list-item>
              </template>
            </a-list>
          </div>
        </template>

        <!-- 出边关系 -->
        <template v-if="relations.outgoing.length > 0">
          <div class="relation-group">
            <div class="relation-title">出边关系</div>
            <a-list size="small" :data-source="relations.outgoing">
              <template #renderItem="{ item }">
                <a-list-item>
                  <span>{{ item.source.name }}</span>
                  <a-tag :color="getRelationTypeColor(item.type)" style="margin: 0 8px">
                    {{ getRelationTypeName(item.type) }}
                  </a-tag>
                  <span>{{ item.target.name }}</span>
                </a-list-item>
              </template>
            </a-list>
          </div>
        </template>
      </template>
    </a-card>
  </div>
</template>

<script setup>
import { 
  getEntityTypeName, 
  getEntityTypeColor,
  getRelationTypeName, 
  getRelationTypeColor 
} from '../config/entityConfig'

const props = defineProps({
  node: {
    type: Object,
    default: null
  },
  relations: {
    type: Object,
    default: () => ({ incoming: [], outgoing: [] })
  }
})
</script>

<style scoped>
.node-detail {
  position: absolute;
  top: 100px;
  right: 20px;
  width: 400px;
  max-height: calc(100vh - 140px);
  overflow-y: auto;
  z-index: 1000;
}

/* 卡片样式 - 使用主题变量 */
.detail-card {
  background: var(--bg-tertiary);
  backdrop-filter: blur(8px);
  box-shadow: var(--shadow-lg);
  border-radius: var(--radius-xl);
  border: 1px solid var(--border-medium);
  transition: all var(--transition-base);
}

/* 浅色主题下的卡片头部 */
:deep(.ant-card-head) {
  border-bottom: 1px solid var(--border-medium);
  padding: 16px 20px;
  background: var(--bg-tertiary);
  border-radius: var(--radius-xl) var(--radius-xl) 0 0;
}

:deep(.ant-card-head-title) {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
}

:deep(.ant-card-body) {
  padding: var(--spacing-5);
  color: var(--text-primary);
}

/* 标题样式 - 使用主题变量 */
.section-title {
  margin: var(--spacing-4) 0 var(--spacing-3);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
  padding-left: var(--spacing-3);
  border-left: 3px solid var(--primary-color);
}

/* 关系组样式 - 使用主题变量 */
.relation-group {
  margin-bottom: var(--spacing-5);
  background: var(--bg-secondary);
  border-radius: var(--radius-lg);
  padding: var(--spacing-4);
  border: 1px solid var(--border-light);
}

.relation-title {
  margin-bottom: var(--spacing-3);
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  font-weight: var(--font-weight-medium);
}

/* 描述列表样式 - 使用主题变量 */
:deep(.ant-descriptions) {
  background: var(--bg-tertiary);
  border-radius: var(--radius-lg);
  overflow: hidden;
  border: 1px solid var(--border-light);
}

:deep(.ant-descriptions-item-label) {
  width: 120px;
  font-weight: var(--font-weight-medium);
  background: var(--bg-secondary);
  color: var(--text-secondary);
  border-right: 1px solid var(--border-split);
}

:deep(.ant-descriptions-item-content) {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

/* 列表项样式 - 使用主题变量 */
:deep(.ant-list-item) {
  padding: var(--spacing-3) var(--spacing-4);
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
  background: var(--bg-tertiary);
  color: var(--text-primary);
  border: 1px solid transparent;
}

:deep(.ant-list-item:hover) {
  background: var(--bg-secondary);
  border-color: var(--border-medium);
}

:deep(.ant-tag) {
  margin: 0;
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--radius-sm);
  font-weight: var(--font-weight-medium);
  color: var(--text-primary);
  border: 1px solid var(--border-medium);
}

/* 自定义滚动条样式 - 使用主题变量 */
.node-detail::-webkit-scrollbar {
  width: 6px;
}

.node-detail::-webkit-scrollbar-track {
  background: var(--bg-secondary);
  border-radius: 3px;
}

.node-detail::-webkit-scrollbar-thumb {
  background: var(--border-medium);
  border-radius: 3px;
}

.node-detail::-webkit-scrollbar-thumb:hover {
  background: var(--primary-color);
}

/* 深色主题下的额外样式调整 */
[data-theme="dark"] .detail-card {
  background: var(--bg-primary); /* ✅ 修复：使用CSS变量 */
  box-shadow: var(--shadow-lg);
}

[data-theme="dark"] :deep(.ant-card-head) {
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量 */
  border-bottom-color: var(--border-light);
}

[data-theme="dark"] .relation-group {
  background: var(--bg-tertiary); /* ✅ 修复：使用CSS变量 */
  border-color: var(--border-medium);
}

[data-theme="dark"] :deep(.ant-descriptions) {
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量 */
  border-color: var(--border-medium);
}

[data-theme="dark"] :deep(.ant-descriptions-item-label) {
  background: var(--bg-tertiary); /* ✅ 修复：使用CSS变量 */
  border-right-color: var(--border-light);
  color: var(--text-secondary);
}

[data-theme="dark"] :deep(.ant-descriptions-item-content) {
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量 */
  color: var(--text-primary);
}

[data-theme="dark"] :deep(.ant-list-item) {
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量 */
  border-color: var(--border-light);
}

[data-theme="dark"] :deep(.ant-list-item:hover) {
  background: var(--bg-tertiary); /* ✅ 修复：使用CSS变量 */
  border-color: var(--primary-color);
}

[data-theme="dark"] :deep(.ant-tag) {
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量 */
  border-color: var(--primary-color);
  color: var(--text-primary);
}
</style>