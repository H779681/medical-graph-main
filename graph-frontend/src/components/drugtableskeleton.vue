<template>
  <div class="tables-container">
    <div v-for="i in 3" :key="i" class="table-card skeleton-card">
      <!-- 头部骨架 -->
      <div class="skeleton-header">
        <div class="skeleton-title"></div>
        <div class="skeleton-count"></div>
      </div>

      <!-- 表格骨架 -->
      <div class="table-container skeleton-table">
        <!-- 表头骨架 -->
        <div class="skeleton-thead">
          <div class="skeleton-th"></div>
          <div class="skeleton-th"></div>
        </div>

        <!-- 表格行骨架 -->
        <div v-for="j in 10" :key="j" class="skeleton-row">
          <div class="skeleton-cell" :style="{ animationDelay: `${j * 0.05}s` }"></div>
          <div class="skeleton-cell long" :style="{ animationDelay: `${j * 0.05}s` }"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'DrugTableSkeleton'
};
</script>

<style scoped>
.tables-container {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
  justify-content: space-between;
}

.table-card {
  flex: 1;
  min-width: 280px;
  max-width: calc(33.33% - 20px);
  background: var(--card-bg);
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

/* 头部骨架 */
.skeleton-header {
  display: flex;
  justify-content: center;
  align-items: baseline;
  margin-bottom: 20px;
  padding-bottom: 12px;
  position: relative;
}

.skeleton-title {
  width: 120px;
  height: 28px;
  background: linear-gradient(90deg, #e0e0e0 25%, #f0f0f0 50%, #e0e0e0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

.skeleton-count {
  position: absolute;
  right: 0;
  width: 80px;
  height: 16px;
  background: linear-gradient(90deg, #e0e0e0 25%, #f0f0f0 50%, #e0e0e0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

/* 表格骨架 */
.skeleton-table {
  height: 800px;
  background: var(--white);
  border: 1px solid var(--border-gray);
  border-radius: 8px;
  overflow: hidden;
}

.skeleton-thead {
  display: flex;
  background: var(--primary-color);
  padding: 14px 12px;
}

.skeleton-th {
  flex: 1;
  height: 20px;
  background: linear-gradient(90deg, rgba(255,255,255,0.2) 25%, rgba(255,255,255,0.4) 50%, rgba(255,255,255,0.2) 75%);
  background-size: 200% 100%;
  animation: shimmer-light 1.5s infinite;
  border-radius: 2px;
  margin: 0 6px;
}

.skeleton-th:last-child {
  margin-right: 0;
}

/* 行骨架 */
.skeleton-row {
  display: flex;
  padding: 12px;
  border-bottom: 1px solid var(--border-gray);
}

.skeleton-row:nth-child(even) {
  background: rgba(89, 119, 55, 0.02);
}

.skeleton-cell {
  flex: 0.4;
  height: 20px;
  margin: 0 6px;
  background: linear-gradient(90deg, #e8e8e8 25%, #f5f5f5 50%, #e8e8e8 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

.skeleton-cell.long {
  flex: 0.6;
}

.skeleton-row:nth-child(1) .skeleton-cell { animation-delay: 0s; }
.skeleton-row:nth-child(2) .skkeleton-cell { animation-delay: 0.05s; }
.skeleton-row:nth-child(3) .skeleton-cell { animation-delay: 0.1s; }
.skeleton-row:nth-child(4) .skeleton-cell { animation-delay: 0.15s; }
.skeleton-row:nth-child(5) .skeleton-cell { animation-delay: 0.2s; }
.skeleton-row:nth-child(6) .skeleton-cell { animation-delay: 0.25s; }
.skeleton-row:nth-child(7) .skeleton-cell { animation-delay: 0.3s; }
.skeleton-row:nth-child(8) .skeleton-cell { animation-delay: 0.35s; }
.skeleton-row:nth-child(9) .skeleton-cell { animation-delay: 0.4s; }
.skeleton-row:nth-child(10) .skeleton-cell { animation-delay: 0.45s; }

/* 动画 */
@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}

@keyframes shimmer-light {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}

/* 响应式 */
@media (max-width: 1024px) {
  .tables-container {
    flex-direction: column;
  }

  .table-card {
    max-width: 100%;
    margin-bottom: 20px;
  }

  .skeleton-table {
    height: 500px;
  }
}

@media (max-width: 768px) {
  .skeleton-table {
    height: 400px;
  }

  .skeleton-title {
    width: 100px;
    height: 24px;
  }

  .skeleton-count {
    width: 60px;
    height: 14px;
  }
}
</style>