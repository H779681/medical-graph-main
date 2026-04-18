<template>
  <div class="drug-table-section" :class="`table-${tableType}`">
    <!-- 表格标题 -->
    <div class="table-title-bar">
      <h2 class="section-title">{{ title }}</h2>
      <span class="record-count">{{ drugList.length }} 条记录</span>
    </div>

    <!-- 虚拟滚动容器 -->
    <div
      ref="containerRef"
      class="table-container"
      @scroll="handleScroll"
    >
      <div
        class="table-content"
        :style="{ height: totalHeight + 'px' }"
      >
        <table class="data-table">
          <thead>
            <tr>
              <th v-if="showCategoryColumn">分类</th>
              <th>药物名称</th>
              <th>靶点信息</th>
            </tr>
          </thead>
          <tbody :style="{ transform: `translateY(${offset}px)` }">
            <tr
              v-for="drug in visibleItems"
              :key="drug.drugbank_id"
              class="clickable-row"
              tabindex="0"
              role="button"
              :aria-label="`查看 ${drug.name} 的详细信息`"
              @click="handleRowClick(drug)"
              @keydown.enter="handleRowClick(drug)"
              @keydown.space.prevent="handleRowClick(drug)"
            >
              <td v-if="showCategoryColumn" class="category-cell">
                <span class="category-tag" :class="getCategoryClass(drug)">
                  {{ getCategoryLabel(drug) }}
                </span>
              </td>
              <td class="drug-name-cell">
                <span class="drug-name">{{ drug.name }}</span>
                <span class="drug-id" v-if="drug.drugbank_id">{{ drug.drugbank_id }}</span>
              </td>
              <td class="targets-cell" v-html="formatTargets(drug.targets)"></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue';
import { useVirtualScroll } from '../composables/useVirtualScroll.js';

export default {
  name: 'DrugTable',

  props: {
    /**
     * 药物列表
     */
    drugList: {
      type: Array,
      required: true,
      default: () => []
    },

    /**
     * 表格标题
     */
    title: {
      type: String,
      required: true
    },

    /**
     * 表格类型（approved/investigational/withdrawn）
     */
    tableType: {
      type: String,
      default: 'default'
    },

    /**
     * 是否显示分类列
     */
    showCategoryColumn: {
      type: Boolean,
      default: false
    },

    /**
     * 格式化函数（用于靶点列）
     */
    formatTargets: {
      type: Function,
      default: (content) => {
        if (!content) return '';
        return content.split(',').join('<br>');
      }
    }
  },

  emits: ['row-click'],

  setup(props, { emit }) {
    const ROW_HEIGHT = 60; // 增加行高以容纳更多信息
    const BUFFER_SIZE = 20; // 增加缓冲区，提升大数据量下的滚动性能

    // 使用虚拟滚动 composable
    const {
      containerRef,
      visibleCount,
      startIndex,
      offset,
      handleScroll,
      resetScroll,
      getTotalHeight
    } = useVirtualScroll({
      rowHeight: ROW_HEIGHT,
      bufferSize: BUFFER_SIZE
    });

    // 总高度
    const totalHeight = computed(() => getTotalHeight(props.drugList.length));

    // 总记录数
    const total = computed(() => props.drugList.length);

    // 可见项
    const visibleItems = computed(() => {
      const endIndex = Math.min(
        startIndex.value + visibleCount.value,
        props.drugList.length
      );
      return props.drugList.slice(startIndex.value, endIndex);
    });

    // 行点击处理
    const handleRowClick = (drug) => {
      emit('row-click', drug);
    };

    // 获取药物分类
    const getDrugCategory = (drug) => {
      const groups = drug.groups || drug.drug_groups || [];
      let groupsArray = Array.isArray(groups) ? groups : [];
      
      if (typeof groups === 'string') {
        try {
          groupsArray = JSON.parse(groups);
        } catch (e) {
          groupsArray = groups.split(/[;,]/).map(g => g.trim()).filter(g => g);
        }
      }
      
      if (groupsArray.includes('withdrawn')) {
        return 'withdrawn';
      } else if (groupsArray.includes('approved')) {
        return 'approved';
      } else {
        return 'investigational';
      }
    };

    // 获取分类标签
    const getCategoryLabel = (drug) => {
      const category = getDrugCategory(drug);
      const labels = {
        approved: '认证',
        investigational: '实验',
        withdrawn: '撤回'
      };
      return labels[category] || '未知';
    };

    // 获取分类样式类
    const getCategoryClass = (drug) => {
      const category = getDrugCategory(drug);
      return `category-${category}`;
    };

    return {
      containerRef,
      visibleCount,
      startIndex,
      offset,
      handleScroll,
      totalHeight,
      total,
      visibleItems,
      handleRowClick,
      getDrugCategory,
      getCategoryLabel,
      getCategoryClass
    };
  }
};
</script>

<style scoped>
/* 药物表格区域 - 扁平化设计 */
.drug-table-section {
  margin-bottom: 40px;
  animation: slideInUp 0.6s ease-out;
}

/* 表格标题栏 */
.table-title-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  margin-bottom: 8px;
  border-bottom: 2px solid #e8e8e8;
}

.section-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary); /* 优化：使用主文本色，对比度 15.3:1 */
  margin: 0;
  letter-spacing: 0.5px;
}

.record-count {
  font-size: var(--font-size-sm);
  color: var(--text-secondary); /* 优化：使用次要文本色，对比度 8.9:1 */
  font-weight: var(--font-weight-medium);
}

/* 状态主题色 - 标题边框 */
.table-approved .table-title-bar {
  border-bottom-color: var(--success);
}

.table-approved .section-title {
  color: var(--success-dark); /* 优化：使用成功深色 */
}

.table-investigational .table-title-bar {
  border-bottom-color: var(--info);
}

.table-investigational .section-title {
  color: var(--info-dark); /* 优化：使用信息深色 */
}

.table-withdrawn .table-title-bar {
  border-bottom-color: var(--error);
}

.table-withdrawn .section-title {
  color: var(--error-dark); /* 优化：使用错误深色 */
}

/* 表格容器 - 适应父容器宽度 */
.table-container {
  width: 100%;
  max-width: 100%;
  margin: 0 auto;
  overflow-x: auto;
  overflow-y: auto;
  max-height: 700px;
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  background: var(--bg-primary);
  position: relative;
}

.table-content {
  position: relative;
  min-height: 200px;
}

/* 数据表格 - 使用auto布局允许列宽自适应 */
.data-table {
  width: 100%;
  min-width: 800px;
  border-collapse: collapse;
  table-layout: auto;
}

.data-table thead {
  background: var(--primary-gradient-horizontal);
  position: sticky;
  top: 0;
  z-index: 10;
  box-shadow: var(--shadow-md);
}

.data-table th {
  padding: var(--spacing-4);
  text-align: left;
  color: var(--text-inverse);
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-base);
  border-bottom: 2px solid var(--primary-dark);
  white-space: nowrap;
  height: 50px;
  vertical-align: middle;
  letter-spacing: 0.5px;
}

.data-table th:first-child {
  text-align: center;
}

.data-table th:last-child {
  border-right: none;
}

/* 药物名称列宽度设置 */
.data-table th:nth-child(2),
.data-table td:nth-child(2) {
  width: auto;
  min-width: 200px;
  overflow: visible;
}

.data-table td {
  padding: var(--spacing-4);
  text-align: left;
  color: var(--text-primary); /* 优化：使用主文本色 */
  font-size: var(--font-size-sm);
  border-bottom: 1px solid var(--border-light);
  line-height: var(--line-height-normal);
  vertical-align: middle;
  overflow: visible;
  text-overflow: clip;
  white-space: normal;
  height: auto;
  min-height: 60px;
}

/* 靶点信息列允许换行 */
.data-table td.targets-cell {
  white-space: normal;
  overflow: visible;
  text-overflow: clip;
  line-height: var(--line-height-relaxed);
  vertical-align: top;
}

/* 药物名称单元格 - 优化显示，允许完整显示 */
.drug-name-cell {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
  overflow: visible;
}

.drug-name {
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary); /* 优化：使用主文本色 */
  font-size: var(--font-size-sm);
  line-height: var(--line-height-tight);
  overflow: visible;
  text-overflow: clip;
  white-space: normal;
  word-break: break-word;
  overflow-wrap: break-word;
}

.drug-id {
  font-size: var(--font-size-xs);
  color: var(--text-secondary); /* 优化：使用次要文本色 */
  font-family: 'Courier New', monospace;
  background: var(--bg-tertiary);
  padding: var(--spacing-1) var(--spacing-2);
  border-radius: var(--radius-xs);
  display: inline-block;
  width: fit-content;
  white-space: nowrap;
}

/* 靶点单元格 - 优化显示 */
.targets-cell {
  color: var(--text-secondary); /* 优化：使用次要文本色 */
  font-size: var(--font-size-sm);
  line-height: var(--line-height-relaxed);
  word-break: break-word;
  white-space: normal;
}

/* 分类列 */
.category-cell {
  text-align: center;
  vertical-align: middle;
  overflow: visible;
}

.category-tag {
  display: inline-block;
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  white-space: nowrap;
}

/* 认证药物标签 */
.category-approved {
  background: var(--success-bg);
  color: var(--success); /* 优化：使用成功色 */
  border: 1px solid var(--success-border);
}

/* 实验药物标签 */
.category-investigational {
  background: var(--info-bg);
  color: var(--info); /* 优化：使用信息色 */
  border: 1px solid var(--info-border);
}

/* 撤回药物标签 */
.category-withdrawn {
  background: var(--error-bg);
  color: var(--error); /* 优化：使用错误色 */
  border: 1px solid var(--error-border);
}

.data-table tbody tr:nth-child(even) {
  background: var(--bg-secondary);
}

.data-table tbody tr:hover {
  background: var(--primary-50); /* ✅ 修复：使用CSS变量 */
  transition: all 0.3s ease;
  transform: scale(1.005);
  box-shadow: var(--shadow-xs);
}

.table-approved .data-table tbody tr:hover {
  background: var(--success-bg); /* ✅ 修复：使用CSS变量 */
}

.table-investigational .data-table tbody tr:hover {
  background: var(--info-bg); /* ✅ 修复：使用CSS变量 */
}

.table-withdrawn .data-table tbody tr:hover {
  background: var(--error-bg); /* ✅ 修复：使用CSS变量 */
}

.data-table tbody tr.clickable-row {
  cursor: pointer;
}

.data-table tbody tr.clickable-row:focus {
  outline: 2px solid #597737;
  outline-offset: -2px;
}

/* 列宽设置 - 固定宽度 */
/* 分类列（如果有） */
.data-table th:first-child,
.data-table td:first-child {
  width: 120px; /* 分类列固定宽度 */
  text-align: center;
}

/* 靶点信息列 */
.data-table th:last-child,
.data-table td:last-child {
  width: auto; /* 靶点信息列占据剩余空间 */
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .drug-table-section {
    margin-bottom: 30px;
  }

  .table-container {
    max-width: 1200px; /* 平板端最大宽度 */
  }

  .data-table th,
  .data-table td {
    padding: 12px 10px;
    font-size: 0.85rem;
  }

  .section-title {
    font-size: 1.2rem;
  }

  /* 调整列宽 */
  .data-table th:nth-child(1),
  .data-table td:nth-child(1) {
    width: 100px;
  }

  .data-table th:nth-child(2),
  .data-table td:nth-child(2) {
    width: 250px;
  }
}

@media (max-width: 768px) {
  .drug-table-section {
    margin-bottom: 24px;
  }

  .table-container {
    max-width: 100%; /* 手机端占据全宽 */
  }

  .table-title-bar {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }

  .record-count {
    font-size: 0.85rem;
  }

  .section-title {
    font-size: 1.1rem;
  }

  .data-table th,
  .data-table td {
    padding: 10px 8px;
    font-size: 0.8rem;
  }

  /* 调整列宽 */
  .data-table th:nth-child(1),
  .data-table td:nth-child(1) {
    width: 80px;
  }

  .data-table th:nth-child(2),
  .data-table td:nth-child(2) {
    width: 200px;
  }
  
  .drug-name-cell {
    gap: 2px;
  }
  
  .drug-name {
    font-size: 0.9rem;
  }
  
  .drug-id {
    font-size: 0.7rem;
  }
}

/* 动画定义 */
@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>