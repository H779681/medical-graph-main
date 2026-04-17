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
  font-size: 1.3rem;
  font-weight: 600;
  color: #333;
  margin: 0;
  letter-spacing: 0.5px;
}

.record-count {
  font-size: 0.9rem;
  color: #666;
  font-weight: 500;
}

/* 状态主题色 - 标题边框 */
.table-approved .table-title-bar {
  border-bottom-color: #52c41a;
}

.table-approved .section-title {
  color: #52c41a;
}

.table-investigational .table-title-bar {
  border-bottom-color: #1890ff;
}

.table-investigational .section-title {
  color: #1890ff;
}

.table-withdrawn .table-title-bar {
  border-bottom-color: #ff4d4f;
}

.table-withdrawn .section-title {
  color: #ff4d4f;
}

/* 表格容器 - 适应父容器宽度 */
.table-container {
  width: 100%; /* 占据父容器宽度 */
  max-width: 100%; /* 继承父容器的宽度限制 */
  margin: 0 auto; /* 居中显示 */
  overflow-x: auto; /* 允许水平滚动 */
  overflow-y: auto; /* 保持垂直滚动以支持虚拟滚动 */
  max-height: 700px; /* 使用max-height而非height */
  border: 1px solid #e8e8e8;
  border-radius: 6px;
  background: white;
  position: relative;
}

.table-content {
  position: relative;
  min-height: 200px; /* 最小高度，避免空表格太矮 */
}

/* 数据表格 - 使用auto布局允许列宽自适应 */
.data-table {
  width: 100%;
  min-width: 800px; /* 最小宽度确保三列内容完整显示 */
  border-collapse: collapse;
  table-layout: auto; /* 改为auto布局，允许列宽根据内容自适应 */
}

.data-table thead {
  background: linear-gradient(135deg, #597737 0%, #6b8e44 100%);
  position: sticky;
  top: 0;
  z-index: 10;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.data-table th {
  padding: 14px 16px; /* 固定内边距 */
  text-align: left;
  color: white;
  font-weight: 600;
  font-size: 0.95rem;
  border-bottom: 2px solid #4a6330;
  white-space: nowrap; /* 表头不换行 */
  height: 50px; /* 固定表头高度 */
  vertical-align: middle; /* 垂直居中 */
  letter-spacing: 0.5px;
}

.data-table th:first-child {
  text-align: center; /* 分类列表头居中 */
}

.data-table th:last-child {
  border-right: none;
}

/* 药物名称列宽度设置 */
.data-table th:nth-child(2),
.data-table td:nth-child(2) {
  width: auto; /* 自动宽度 */
  min-width: 200px; /* 最小宽度确保药物名称可读 */
  overflow: visible; /* 允许内容完整显示 */
}

.data-table td {
  padding: 14px 16px; /* 增加内边距，避免文字紧贴边框 */
  text-align: left;
  color: #333;
  font-size: 0.9rem;
  border-bottom: 1px solid #e8e8e8;
  line-height: 1.5; /* 统一行高 */
  vertical-align: middle; /* 垂直居中 */
  overflow: visible; /* 显示完整内容 */
  text-overflow: clip; /* 不显示省略号 */
  white-space: normal; /* 允许换行 */
  height: auto; /* 自动高度，根据内容调整 */
  min-height: 60px; /* 最小行高 */
}

/* 靶点信息列允许换行 */
.data-table td.targets-cell {
  white-space: normal; /* 允许换行 */
  overflow: visible; /* 显示完整内容 */
  text-overflow: clip; /* 不显示省略号 */
  line-height: 1.6;
  vertical-align: top; /* 顶部对齐 */
}

/* 药物名称单元格 - 优化显示，允许完整显示 */
.drug-name-cell {
  display: flex;
  flex-direction: column;
  gap: 4px; /* 减小间距 */
  overflow: visible; /* 允许完整显示 */
}

.drug-name {
  font-weight: 600;
  color: #333;
  font-size: 0.9rem;
  line-height: 1.4;
  overflow: visible; /* 允许完整显示 */
  text-overflow: clip; /* 不显示省略号 */
  white-space: normal; /* 允许换行 */
  word-break: break-word; /* 长单词可以换行 */
  overflow-wrap: break-word; /* 允许在单词内换行 */
}

.drug-id {
  font-size: 0.75rem;
  color: #666;
  font-family: 'Courier New', monospace;
  background: #f5f5f5;
  padding: 2px 8px;
  border-radius: 4px;
  display: inline-block;
  width: fit-content;
  white-space: nowrap; /* ID不换行 */
}

/* 靶点单元格 - 优化显示 */
.targets-cell {
  color: #666;
  font-size: 0.85rem;
  line-height: 1.8;
  word-break: break-word; /* 长内容自动换行 */
  white-space: normal; /* 允许换行 */
}

/* 分类列 */
.category-cell {
  text-align: center;
  vertical-align: middle;
  overflow: visible; /* 确保标签完整显示 */
}

.category-tag {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 600;
  white-space: nowrap;
}

/* 认证药物标签 */
.category-approved {
  background: rgba(82, 196, 26, 0.1);
  color: #52c41a;
  border: 1px solid rgba(82, 196, 26, 0.3);
}

/* 实验药物标签 */
.category-investigational {
  background: rgba(24, 144, 255, 0.1);
  color: #1890ff;
  border: 1px solid rgba(24, 144, 255, 0.3);
}

/* 撤回药物标签 */
.category-withdrawn {
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
  border: 1px solid rgba(255, 77, 79, 0.3);
}

.data-table tbody tr:nth-child(even) {
  background: #fafafa;
}

.data-table tbody tr:hover {
  background: rgba(89, 119, 55, 0.08);
  transition: all 0.3s ease;
  transform: scale(1.005);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.table-approved .data-table tbody tr:hover {
  background: rgba(82, 196, 26, 0.08);
}

.table-investigational .data-table tbody tr:hover {
  background: rgba(24, 144, 255, 0.08);
}

.table-withdrawn .data-table tbody tr:hover {
  background: rgba(255, 77, 79, 0.08);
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
