<template>
  <div class="info-card" :style="style">
    <div class="info-card-header">
      <span :class="['type-tag', `type-${node.type}`]">
        {{ node.type }}
      </span>
      <h3>{{ node.id }}</h3>
      <button class="close-button" @click="$emit('close')">×</button>
    </div>
    <div class="info-card-content">
      <div class="info-section" v-if="relations.incoming.length">
        <h4>被影响</h4>
        <ul>
          <li v-for="rel in relations.incoming" :key="rel.id">
            {{ rel.source }} <span class="relation-text">{{ rel.relation }}</span>
          </li>
        </ul>
      </div>
      <div class="info-section" v-if="relations.outgoing.length">
        <h4>影响</h4>
        <ul>
          <li v-for="rel in relations.outgoing" :key="rel.id">
            <span class="relation-text">{{ rel.relation }}</span> {{ rel.target }}
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'InfoCard',
  props: {
    node: {
      type: Object,
      required: true
    },
    relations: {
      type: Object,
      required: true
    },
    style: {
      type: Object,
      default: () => ({
        top: '20px',
        left: '20px'
      })
    }
  },
  emits: ['close']
}
</script>

<style scoped>
.info-card {
  position: absolute;
  width: 300px;
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-lg);
  z-index: 1000;
  overflow: hidden;
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.info-card-header {
  padding: var(--spacing-4);
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-light);
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
}

.info-card-header h3 {
  margin: 0;
  flex-grow: 1;
  font-size: var(--font-size-lg);
  color: var(--text-primary); /* 优化：使用主文本色，对比度 15.3:1 */
}

.type-tag {
  padding: var(--spacing-1) var(--spacing-2);
  border-radius: var(--radius-xs);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
}

.type-药品 {
  background: var(--error-bg);
  color: var(--error-dark); /* 优化：使用错误深色，提升对比度 */
}

.type-症状 {
  background: var(--success-bg);
  color: var(--success-dark); /* 优化：使用成功深色 */
}

.type-疾病 {
  background: var(--info-bg);
  color: var(--info-dark); /* 优化：使用信息深色 */
}

.close-button {
  background: none;
  border: none;
  font-size: var(--font-size-xl);
  color: var(--text-tertiary); /* 优化：使用三级文本色，对比度 5.8:1 */
  cursor: pointer;
  padding: var(--spacing-1) var(--spacing-2);
  transition: all var(--transition-base);
}

.close-button:hover {
  color: var(--text-secondary); /* 优化：悬停时使用次要文本色 */
}

.info-card-content {
  padding: var(--spacing-4);
}

.info-section {
  margin-bottom: var(--spacing-4);
}

.info-section h4 {
  margin: 0 0 var(--spacing-2) 0;
  color: var(--text-secondary); /* 优化：使用次要文本色，对比度 8.9:1 */
  font-size: var(--font-size-sm);
}

.info-section ul {
  margin: 0;
  padding: 0;
  list-style: none;
}

.info-section li {
  padding: var(--spacing-2) 0;
  color: var(--text-primary); /* 优化：使用主文本色 */
  font-size: var(--font-size-sm);
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.relation-text {
  color: var(--text-secondary); /* 优化：使用次要文本色 */
  font-size: var(--font-size-xs);
  background: var(--bg-tertiary);
  padding: var(--spacing-1) var(--spacing-2);
  border-radius: var(--radius-xs);
}
</style>
