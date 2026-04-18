<template>
  <div class="detail-overlay" v-if="showDetail" @click="closeDetail">
    <div class="detail-content" @click.stop>
      <!-- 详情头部 -->
      <div class="detail-header">
        <div class="header-left">
          <span class="drug-icon">💊</span>
          <div class="header-info">
            <h2>{{ drug.name }}</h2>
            <span class="drug-id-badge">{{ drug.drugbank_id }}</span>
          </div>
        </div>
        <span class="close-btn" @click="closeDetail" title="关闭">×</span>
      </div>

      <!-- 详情主体 -->
      <div class="detail-body">
        <!-- 基本信息 -->
        <div class="detail-section basic-section">
          <h3><InfoCircleOutlined /> 基本信息</h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">药物名称</span>
              <span class="info-value highlight">{{ drug.name }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">DrugBank ID</span>
              <span class="info-value code">{{ drug.drugbank_id }}</span>
            </div>
            <div class="info-item" v-if="drug.cas_number">
              <span class="info-label">CAS号</span>
              <span class="info-value">{{ drug.cas_number }}</span>
            </div>
            <div class="info-item" v-if="drug.groups && drug.groups.length > 0">
              <span class="info-label">药物状态</span>
              <div class="status-tags">
                <a-tag 
                  v-for="(group, index) in parseGroups(drug.groups)" 
                  :key="index"
                  :color="getStatusColor(group)"
                  class="status-tag"
                >
                  {{ group }}
                </a-tag>
              </div>
            </div>
          </div>
        </div>

        <!-- 适应症 -->
        <div class="detail-section" v-if="drug.indication">
          <h3><MedicineBoxOutlined /> 适应症</h3>
          <div class="text-content indication-text">
            {{ drug.indication }}
          </div>
        </div>

        <!-- 靶点信息 -->
        <div class="detail-section" v-if="drug.targets">
          <h3><AimOutlined /> 靶点信息</h3>
          <div class="targets-list">
            <div 
              v-for="(target, index) in parseTargets(drug.targets)" 
              :key="index"
              class="target-item"
            >
              <span class="target-bullet">●</span>
              <span class="target-name">{{ target }}</span>
            </div>
          </div>
        </div>

        <!-- 治疗类别 -->
        <div class="detail-section" v-if="drug.therapeutic_categories">
          <h3><TagsOutlined /> 治疗类别</h3>
          <div class="text-content">
            {{ drug.therapeutic_categories }}
          </div>
        </div>

        <!-- 描述信息 -->
        <div class="detail-section" v-if="drug.description">
          <h3><FileTextOutlined /> 药物描述</h3>
          <div class="text-content description-text">
            {{ drug.description }}
          </div>
        </div>

        <!-- 撤回信息 -->
        <div class="detail-section warning-section" v-if="drug.withdrawn_reason || isWithdrawn(drug)">
          <h3><WarningOutlined /> 撤回信息</h3>
          <div class="warning-content">
            <p class="warning-reason">{{ drug.withdrawn_reason || '该药物已被撤回' }}</p>
          </div>
        </div>
      </div>

      <!-- 底部操作栏 -->
      <div class="detail-footer">
        <a-button @click="closeDetail">关闭</a-button>
      </div>
    </div>
  </div>
</template>

<script>
import { InfoCircleOutlined, MedicineBoxOutlined, AimOutlined, TagsOutlined, FileTextOutlined, WarningOutlined } from '@ant-design/icons-vue';

export default {
  name: 'DrugRowDetail',
  
  components: {
    InfoCircleOutlined,
    MedicineBoxOutlined,
    AimOutlined,
    TagsOutlined,
    FileTextOutlined,
    WarningOutlined
  },
  
  props: {
    drug: {
      type: Object,
      required: true
    },
    visible: {
      type: Boolean,
      default: false
    }
  },
  
  data() {
    return {
      showDetail: this.visible
    };
  },
  
  watch: {
    visible(newVal) {
      this.showDetail = newVal;
    }
  },
  
  methods: {
    closeDetail() {
      this.showDetail = false;
      this.$emit('close');
    },
    
    // 解析groups字段
    parseGroups(groups) {
      if (!groups) return [];
      if (Array.isArray(groups)) return groups;
      if (typeof groups === 'string') {
        try {
          return JSON.parse(groups);
        } catch (e) {
          return groups.split(/[;,]/).map(g => g.trim()).filter(g => g);
        }
      }
      return [];
    },
    
    // 获取状态颜色
    getStatusColor(status) {
      const colorMap = {
        'approved': 'green',
        'investigational': 'blue',
        'withdrawn': 'red',
        'experimental': 'purple'
      };
      return colorMap[status.toLowerCase()] || 'default';
    },
    
    // 判断是否为撤回药物
    isWithdrawn(drug) {
      const groups = this.parseGroups(drug.groups);
      return groups.includes('withdrawn');
    },
    
    // 解析靶点信息
    parseTargets(targets) {
      if (!targets) return [];
      if (Array.isArray(targets)) {
        return targets.map(t => typeof t === 'object' ? t.name : t);
      }
      if (typeof targets === 'string') {
        try {
          const parsed = JSON.parse(targets);
          if (Array.isArray(parsed)) {
            return parsed.map(t => typeof t === 'object' ? t.name : t);
          }
        } catch (e) {
          // 按逗号或分号分割
          return targets.split(/[;,]/).map(t => t.trim()).filter(t => t);
        }
      }
      return [targets];
    }
  }
}
</script>

<style scoped>
.detail-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6); /* ✅ 保留：遮罩层需要固定深色 */
  backdrop-filter: blur(4px);
  z-index: 9999;
  display: flex;
  justify-content: center;
  align-items: center;
  animation: fadeIn 0.3s ease-out;
}

.detail-content {
  background: var(--bg-primary); /* ✅ 修复：使用CSS变量 */
  border-radius: 16px;
  box-shadow: var(--shadow-2xl);
  width: 90%; /* 占据屏幕90%宽度 */
  max-width: 1200px; /* 最大宽度与主表格相适应 */
  max-height: 85vh;
  overflow-y: auto;
  margin: 20px;
  animation: slideUp 0.4s ease-out;
  display: flex;
  flex-direction: column;
}

/* 详情头部 */
.detail-header {
  background: var(--primary-gradient); /* ✅ 修复：使用CSS变量 */
  color: var(--text-inverse); /* ✅ 修复：使用CSS变量 */
  padding: 24px 32px;
  border-radius: 16px 16px 0 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: var(--shadow-md);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.drug-icon {
  font-size: 3rem;
  animation: bounce 2s infinite;
}

.header-info h2 {
  margin: 0 0 8px 0;
  font-size: 1.5rem;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.drug-id-badge {
  display: inline-block;
  background: rgba(255, 255, 255, 0.2);
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-family: 'Courier New', monospace;
  backdrop-filter: blur(10px);
}

.close-btn {
  cursor: pointer;
  font-size: 2rem;
  line-height: 1;
  padding: 0 8px;
  transition: all 0.3s;
  opacity: 0.8;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
}

.close-btn:hover {
  opacity: 1;
  background: rgba(255, 255, 255, 0.2);
  transform: rotate(90deg);
}

/* 详情主体 */
.detail-body {
  padding: 32px;
  flex: 1;
  overflow-y: auto;
}

.detail-section {
  margin-bottom: 28px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
  animation: fadeInUp 0.5s ease-out;
}

.detail-section:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.detail-section h3 {
  margin-bottom: var(--spacing-4);
  color: var(--text-primary); /* 优化：使用主文本色，对比度 15.3:1 */
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.detail-section h3 .anticon {
  font-size: var(--font-size-xl);
  color: var(--primary-color); /* 优化：使用主题色 */
}

/* 基本信息网格布局 */
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--spacing-4);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
  padding: var(--spacing-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
}

.info-item:hover {
  background: var(--bg-tertiary);
  transform: translateY(-2px);
  box-shadow: var(--shadow-sm);
}

.info-label {
  font-size: var(--font-size-sm);
  color: var(--text-tertiary); /* 优化：使用三级文本色，对比度 5.8:1 */
  font-weight: var(--font-weight-medium);
}

.info-value {
  font-size: var(--font-size-base);
  color: var(--text-primary); /* 优化：使用主文本色 */
  font-weight: var(--font-weight-medium);
}

.info-value.highlight {
  color: var(--primary-color); /* 优化：使用主题色 */
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-md);
}

.info-value.code {
  font-family: 'Courier New', monospace;
  background: var(--bg-primary);
  padding: var(--spacing-1) var(--spacing-2);
  border-radius: var(--radius-xs);
  display: inline-block;
  width: fit-content;
}

/* 状态标签 */
.status-tags {
  display: flex;
  gap: var(--spacing-2);
  flex-wrap: wrap;
}

.status-tag {
  font-size: var(--font-size-sm);
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--radius-full);
  font-weight: var(--font-weight-medium);
}

/* 文本内容 */
.text-content {
  color: var(--text-secondary); /* 优化：使用次要文本色，对比度 8.9:1 */
  line-height: var(--line-height-relaxed);
  font-size: var(--font-size-base);
  text-align: justify;
  padding: var(--spacing-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--primary-color);
}

.indication-text {
  background: var(--warning-bg);
  border-left-color: var(--warning-dark); /* 优化：使用警告深色 */
}

.description-text {
  background: var(--info-bg);
  border-left-color: var(--info-dark); /* 优化：使用信息深色 */
}

/* 靶点列表 */
.targets-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.target-item {
  display: flex;
  align-items: flex-start;
  gap: var(--spacing-3);
  padding: var(--spacing-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
}

.target-item:hover {
  background: var(--bg-tertiary);
  transform: translateX(4px);
}

.target-bullet {
  color: var(--primary-color); /* 优化：使用主题色 */
  font-size: var(--font-size-sm);
  margin-top: var(--spacing-1);
}

.target-name {
  color: var(--text-primary); /* 优化：使用主文本色 */
  font-size: var(--font-size-base);
  line-height: var(--line-height-normal);
  flex: 1;
}

/* 警告部分 */
.warning-section {
  background: var(--error-bg);
  border: 1px solid var(--error-border);
  border-radius: var(--radius-md);
  padding: var(--spacing-4);
}

.warning-section h3 {
  color: var(--error-dark); /* 优化：使用错误深色，提升对比度 */
}

.warning-section h3 .anticon {
  color: var(--error-dark);
}

.warning-content {
  padding: var(--spacing-3);
  background: var(--bg-primary);
  border-radius: var(--radius-sm);
}

.warning-reason {
  margin: 0;
  color: var(--error-dark); /* 优化：使用错误深色 */
  font-size: var(--font-size-base);
  line-height: var(--line-height-normal);
}

/* 底部操作栏 */
.detail-footer {
  padding: 20px 32px;
  border-top: 1px solid var(--border-light);
  display: flex;
  justify-content: flex-end;
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量 */
  border-radius: 0 0 16px 16px;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .detail-content {
    width: 95%; /* 平板端占据95%宽度 */
    max-width: 1000px;
  }

  .detail-header {
    padding: 20px 24px;
  }

  .detail-body {
    padding: 24px;
  }

  .info-grid {
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  }
}

@media (max-width: 768px) {
  .detail-content {
    width: 100%; /* 手机端占据全宽 */
    max-width: none;
    margin: 10px;
    max-height: 90vh;
  }

  .detail-header {
    padding: 16px 20px;
  }

  .detail-body {
    padding: 20px;
  }

  .drug-icon {
    font-size: 2rem;
  }

  .header-info h2 {
    font-size: 1.2rem;
  }

  .info-grid {
    grid-template-columns: 1fr; /* 手机端单列布局 */
  }

  .info-value {
    font-size: 0.9rem;
  }

  .text-content {
    font-size: 0.9rem;
  }
}

/* 动画定义 */
@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(50px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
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

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-8px);
  }
}
</style>