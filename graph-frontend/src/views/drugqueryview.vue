<template>
  <div class="drug-query-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1 class="page-title">
        <span class="title-icon">💊</span>
        药物信息查询系统
      </h1>
      <p class="page-subtitle">基于DrugBank数据库的智能药物检索平台</p>
    </div>

    <!-- 搜索区域 -->
    <div class="search-section">
      <div class="search-bar">
        <a-input
          v-model:value="inputValue"
          placeholder="输入疾病名称或药物名称检索..."
          class="search-input"
          size="large"
          @pressEnter="handleSearch"
          @change="handleSearch"
        >
          <template #prefix>
            <SearchOutlined style="color: rgba(0,0,0,.25)" />
          </template>
        </a-input>
        <a-button type="primary" size="large" @click="handleSearch" :loading="loading">
          <template #icon><SearchOutlined /></template>
          搜索
        </a-button>
      </div>
      
      <!-- 统计信息 -->
      <div class="stats-bar" v-if="totalDrugs.length > 0">
        <span 
          class="stat-item stat-total"
          :class="{active: activeCategory === 'all'}"
          @click="switchCategory('all')"
        >
          <AppstoreOutlined />
          全部 ({{ totalDrugs.length }})
        </span>
        <span 
          class="stat-item stat-approved"
          :class="{active: activeCategory === 'approved'}"
          @click="switchCategory('approved')"
        >
          <CheckCircleOutlined />
          认证 ({{ filteredApprovedDrugs.length }})
        </span>
        <span 
          class="stat-item stat-investigational"
          :class="{active: activeCategory === 'investigational'}"
          @click="switchCategory('investigational')"
        >
          <ExperimentOutlined />
          实验 ({{ filteredInvestigationalDrugs.length }})
        </span>
        <span 
          class="stat-item stat-withdrawn"
          :class="{active: activeCategory === 'withdrawn'}"
          @click="switchCategory('withdrawn')"
        >
          <CloseCircleOutlined />
          撤回 ({{ filteredWithdrawnDrugs.length }})
        </span>
      </div>
    </div>

    <!-- 加载中状态 -->
    <div v-if="loading && totalDrugs.length === 0" class="loading-state">
      <a-spin size="large" tip="加载中..." />
    </div>

    <!-- 错误状态 -->
    <div v-if="error && totalDrugs.length === 0" class="error-state">
      <div class="error-icon">⚠️</div>
      <h3 class="error-title">加载数据失败</h3>
      <p class="error-message">{{ error }}</p>
      <a-button type="primary" @click="loadInitialData" class="retry-button">重新加载</a-button>
    </div>

    <!-- 空状态 -->
    <EmptyState
      v-if="!loading && !error && totalDrugs.length === 0 && searchTerm"
      :title="`未找到与 '${searchTerm}' 相关的药物`"
      description="请尝试使用其他关键词进行搜索"
    />

    <EmptyState
      v-if="!loading && !error && totalDrugs.length === 0 && !searchTerm"
      title="暂无药物数据"
      description="数据库中没有药物信息，请联系管理员导入数据"
    />

    <!-- 药物表格 - 一次性加载 -->
    <div v-if="!loading && !error && totalDrugs.length > 0" class="tables-container">
      <!-- 全部药物表格 -->
      <DrugTable 
        v-if="activeCategory === 'all'"
        :drug-list="totalDrugs" 
        title="💊 全部药物"
        :format-targets="formatCellContent"
        table-type="default"
        :show-category-column="true"
        @row-click="showDrugRowDetail"
      />
      
      <!-- 认证药物表格 -->
      <DrugTable 
        v-if="activeCategory === 'approved'"
        :drug-list="filteredApprovedDrugs" 
        title="✅ 认证药物"
        :format-targets="formatCellContent"
        table-type="default"
        :show-category-column="false"
        @row-click="showDrugRowDetail"
      />
      
      <!-- 实验药物表格 -->
      <DrugTable 
        v-if="activeCategory === 'investigational'"
        :drug-list="filteredInvestigationalDrugs" 
        title="🔬 实验药物"
        :format-targets="formatCellContent"
        table-type="default"
        :show-category-column="false"
        @row-click="showDrugRowDetail"
      />
      
      <!-- 撤回药物表格 -->
      <DrugTable 
        v-if="activeCategory === 'withdrawn'"
        :drug-list="filteredWithdrawnDrugs" 
        title="❌ 撤回药物"
        :format-targets="formatCellContent"
        table-type="default"
        :show-category-column="false"
        @row-click="showDrugRowDetail"
      />
    </div>

  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { 
  SearchOutlined, 
  AppstoreOutlined, 
  CheckCircleOutlined, 
  ExperimentOutlined, 
  CloseCircleOutlined 
} from '@ant-design/icons-vue';
import request from '@/utils/request';
import DrugTable from '@/components/drugtable.vue';
import EmptyState from '@/components/emptystate.vue';

export default {
  name: 'DrugQueryView',
  components: {
    SearchOutlined,
    AppstoreOutlined,
    CheckCircleOutlined,
    ExperimentOutlined,
    CloseCircleOutlined,
    DrugTable,
    EmptyState
  },
  setup() {
    // 状态管理
    const totalDrugs = ref([]);
    const searchTerm = ref('');
    const inputValue = ref('');
    const loading = ref(false);
    const error = ref(null);
    const selectedDrug = ref(null);
    const showDrugDetail = ref(false);
    const searchTimer = ref(null);
    const activeCategory = ref('all'); // 当前选中的分类

    // 分类过滤计算属性
    const filteredApprovedDrugs = computed(() => {
      return totalDrugs.value.filter(d => {
        const groups = d.groups || d.drug_groups || [];
        let groupsArray = Array.isArray(groups) ? groups : [];
        if (typeof groups === 'string') {
          try {
            groupsArray = JSON.parse(groups);
          } catch (e) {
            groupsArray = groups.split(/[;,]/).map(g => g.trim()).filter(g => g);
          }
        }
        return groupsArray.includes('approved') && !groupsArray.includes('withdrawn');
      });
    });

    const filteredWithdrawnDrugs = computed(() => {
      return totalDrugs.value.filter(d => {
        const groups = d.groups || d.drug_groups || [];
        let groupsArray = Array.isArray(groups) ? groups : [];
        if (typeof groups === 'string') {
          try {
            groupsArray = JSON.parse(groups);
          } catch (e) {
            groupsArray = groups.split(/[;,]/).map(g => g.trim()).filter(g => g);
          }
        }
        return groupsArray.includes('withdrawn');
      });
    });

    const filteredInvestigationalDrugs = computed(() => {
      return totalDrugs.value.filter(d => {
        const groups = d.groups || d.drug_groups || [];
        let groupsArray = Array.isArray(groups) ? groups : [];
        if (typeof groups === 'string') {
          try {
            groupsArray = JSON.parse(groups);
          } catch (e) {
            groupsArray = groups.split(/[;,]/).map(g => g.trim()).filter(g => g);
          }
        }
        return !groupsArray.includes('approved') && !groupsArray.includes('withdrawn');
      });
    });

    // 格式化单元格内容
    const formatCellContent = (content) => {
      if (!content) return '-';
      
      // 处理数组
      if (Array.isArray(content)) {
        return content.join(', ');
      }
      
      // 处理对象
      if (typeof content === 'object') {
        return JSON.stringify(content);
      }
      
      return content;
    };

    // 显示药物详情
    const showDrugRowDetail = (drug) => {
      selectedDrug.value = drug;
      showDrugDetail.value = true;
    };

    // 关闭药物详情
    const closeDrugDetail = () => {
      showDrugDetail.value = false;
      selectedDrug.value = null;
    };

    // 从后端加载数据(一次性加载全部)
    const loadMoreData = async () => {
      console.log('🔵 loadMoreData 函数被调用');
      console.log('🔵 当前loading状态:', loading.value);
      
      console.log('🔵 开始加载药物数据...');
      console.log('📍 请求URL: /api/drugs');
      console.log('📍 请求参数:', { page: 1, per_page: -1, search: searchTerm.value });
      
      try {
        console.log('📡 正在发送API请求...');
        const response = await request.get('/api/drugs', {
          params: {
            page: 1,
            per_page: -1,
            search: searchTerm.value
          }
        });

        console.log('✅ API响应状态:', response.status);
        console.log('✅ API响应数据:', response.data);

        if (response.data.success) {
          const { drugs, pagination } = response.data.data;
          
          console.log('📦 解析后的数据:');
          console.log('  - 药物数量:', drugs?.length);
          console.log('  - 分页信息:', pagination);
          
          totalDrugs.value = drugs || [];
          
          console.log(`🎉 已加载全部 ${totalDrugs.value.length} 条药物数据`);
        } else {
          console.error('❌ response.data.success 为 false');
          throw new Error(response.data.error || '获取数据失败');
        }

      } catch (err) {
        console.error('❌ 加载药物数据失败 - catch块被触发');
        console.error('❌ 错误对象:', err);
        console.error('❌ 错误消息:', err.message);
        
        if (err.response) {
          console.error('❌ 服务器响应错误:');
          console.error('  - 状态码:', err.response.status);
          console.error('  - 响应数据:', err.response.data);
        } else if (err.request) {
          console.error('❌ 请求已发送但未收到响应');
        } else {
          console.error('❌ 请求配置错误');
        }
        
        error.value = err.response?.data?.error || err.message || '加载数据失败，请稍后重试';
      } finally {
        loading.value = false;
        console.log('🏁 加载完成, loading设置为false');
      }
    };

    // 初始加载
    const loadInitialData = async () => {
      console.log('🚀 loadInitialData 被调用');
      totalDrugs.value = [];
      loading.value = true;
      error.value = null;
      
      await loadMoreData();
      loading.value = false;
      console.log('🏁 loadInitialData 完成, totalDrugs长度:', totalDrugs.value.length);
    };

    // 处理搜索（带防抖）
    const handleSearch = () => {
      if (searchTimer.value) {
        clearTimeout(searchTimer.value);
      }
      
      searchTimer.value = setTimeout(async () => {
        const keyword = inputValue.value.trim();
        searchTerm.value = keyword;
        
        await loadInitialData();
      }, 300);
    };

    // 切换分类
    const switchCategory = (category) => {
      activeCategory.value = category;
    };

    // 组件挂载时加载数据
    onMounted(() => {
      loadInitialData();
    });

    // 组件卸载时清理
    onUnmounted(() => {
      if (searchTimer.value) {
        clearTimeout(searchTimer.value);
      }
    });

    return {
      totalDrugs,
      filteredApprovedDrugs,
      filteredInvestigationalDrugs,
      filteredWithdrawnDrugs,
      searchTerm,
      inputValue,
      loading,
      error,
      activeCategory,
      loadInitialData,
      handleSearch,
      switchCategory,
      formatCellContent,
      showDrugRowDetail,
      closeDrugDetail,
      selectedDrug,
      showDrugDetail
    };
  }
}
</script>

<style scoped>
/**
 * ================================================================================
 * DrugQueryView.vue - 药物查询页面优化（自然和谐版）
 * ================================================================================
 */

.drug-query-page {
  min-height: 100vh;
  background: linear-gradient(180deg, var(--bg-secondary) 0%, var(--white) 100%);
  padding: var(--spacing-6);
}

/* 页面标题 - 应用渐变效果 */
.page-header {
  text-align: center;
  margin-bottom: var(--spacing-8);
  animation: fadeInUp 0.6s ease-out;
}

.page-title {
  font-size: clamp(1.8rem, 4vw, 2.5rem);
  font-weight: var(--font-weight-extrabold);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: var(--spacing-2);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
}

.title-icon {
  font-size: 2.2rem;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
  animation: bounce 2s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}

.page-subtitle {
  font-size: var(--font-size-sm);
  color: var(--text-tertiary);
  line-height: var(--line-height-relaxed);
}

/* 搜索区域 - 增强卡片效果 */
.search-section {
  background: var(--white);
  border-radius: var(--radius-xl);
  padding: var(--spacing-6);
  margin-bottom: var(--spacing-6);
  box-shadow: var(--shadow-md);
  max-width: 1200px;
  margin-left: auto;
  margin-right: auto;
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
  animation: fadeInUp 0.6s ease-out 0.2s both;
}

.search-section:hover {
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

.search-bar {
  display: flex;
  gap: var(--spacing-4);
  margin-bottom: var(--spacing-4);
}

.search-input {
  flex: 1;
  border-radius: var(--radius-lg) !important;
  transition: all var(--transition-fast);
}

.search-input :deep(.ant-input) {
  border-radius: var(--radius-lg) !important;
  padding: var(--spacing-3) var(--spacing-4);
  font-size: var(--font-size-base);
}

.search-input :deep(.ant-input:focus),
.search-input :deep(.ant-input-focused) {
  border-color: var(--primary-color) !important;
  box-shadow: 0 0 0 3px rgba(89, 119, 55, 0.12) !important;
}

.search-bar :deep(.ant-btn-primary) {
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-lg);
  padding: 0 var(--spacing-6);
  height: 48px;
  font-weight: var(--font-weight-semibold);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-primary);
}

.search-bar :deep(.ant-btn-primary:hover) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.stats-bar {
  display: flex;
  gap: var(--spacing-3);
  padding-top: var(--spacing-4);
  border-top: 2px solid var(--border-light);
  flex-wrap: wrap;
}

.stat-item {
  padding: var(--spacing-2) var(--spacing-5);
  background: var(--bg-secondary);
  border-radius: var(--radius-full);
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: var(--spacing-1);
  transition: all var(--transition-base);
  user-select: none;
  border: 2px solid transparent;
  font-weight: var(--font-weight-medium);
  position: relative;
  overflow: hidden;
}

.stat-item::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  transform: translate(-50%, -50%);
  transition: width 0.6s, height 0.6s;
}

.stat-item:hover::before {
  width: 300px;
  height: 300px;
}

.stat-item:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-md);
}

/* 全部 - 橄榄绿主题 */
.stat-total {
  background: var(--primary-50); /* ✅ 修复：使用CSS变量 */
  color: var(--primary-color);
  border-color: var(--primary-100);
}

.stat-total:hover {
  background: var(--primary-100);
}

.stat-total.active {
  background: var(--primary-gradient);
  color: var(--white);
  border-color: var(--primary-color);
  box-shadow: var(--shadow-primary);
  font-weight: var(--font-weight-semibold);
}

/* 认证 - 成功绿 */
.stat-approved {
  background: var(--success-bg); /* ✅ 修复：使用CSS变量 */
  color: var(--success);
  border-color: var(--success-border);
}

.stat-approved:hover {
  background: var(--success-light);
  opacity: 0.7;
}

.stat-approved.active {
  background: linear-gradient(135deg, var(--success) 0%, var(--success-light) 100%);
  color: var(--white);
  border-color: var(--success);
  box-shadow: var(--shadow-success);
  font-weight: var(--font-weight-semibold);
}

/* 实验 - 信息蓝 */
.stat-investigational {
  background: var(--info-bg); /* ✅ 修复：使用CSS变量 */
  color: var(--info);
  border-color: var(--info-border);
}

.stat-investigational:hover {
  background: var(--info-light);
  opacity: 0.7;
}

.stat-investigational.active {
  background: linear-gradient(135deg, var(--info) 0%, var(--info-light) 100%);
  color: var(--white);
  border-color: var(--info);
  box-shadow: var(--shadow-primary);
  font-weight: var(--font-weight-semibold);
}

/* 撤回 - 警告红 */
.stat-withdrawn {
  background: var(--error-bg); /* ✅ 修复：使用CSS变量 */
  color: var(--error);
  border-color: var(--error-border);
}

.stat-withdrawn:hover {
  background: var(--error-light);
  opacity: 0.7;
}

.stat-withdrawn.active {
  background: linear-gradient(135deg, var(--error) 0%, var(--error-light) 100%);
  color: var(--white);
  border-color: var(--error);
  box-shadow: var(--shadow-primary);
  font-weight: var(--font-weight-semibold);
}

/* 加载和错误状态 - 优化视觉效果 */
.loading-state,
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-12) var(--spacing-5);
  background: var(--white);
  border-radius: var(--radius-xl);
  margin-bottom: var(--spacing-6);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
}

.error-icon {
  font-size: 3.5rem;
  margin-bottom: var(--spacing-4);
  animation: shake 0.5s ease-in-out;
}

@keyframes shake {
  0%, 100% { transform: rotate(0deg); }
  25% { transform: rotate(-10deg); }
  75% { transform: rotate(10deg); }
}

.error-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin-bottom: var(--spacing-2);
}

.error-message {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin-bottom: var(--spacing-4);
  line-height: var(--line-height-relaxed);
}

.retry-button {
  margin-top: var(--spacing-2);
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-lg);
  padding: 0 var(--spacing-6);
  height: 44px;
  font-weight: var(--font-weight-semibold);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-primary);
}

.retry-button:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

/* 表格容器 - 增强卡片效果 */
.tables-container {
  background: var(--white);
  border-radius: var(--radius-xl);
  padding: var(--spacing-6);
  box-shadow: var(--shadow-md);
  overflow: visible;
  max-width: 1200px;
  margin: 0 auto;
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
  animation: fadeInUp 0.6s ease-out 0.4s both;
}

.tables-container:hover {
  box-shadow: var(--shadow-lg);
}

/* 响应式设计 - 优化移动端体验 */
@media (max-width: 1200px) {
  .drug-query-page {
    padding: var(--spacing-4);
  }
  
  .page-title {
    font-size: 1.8rem;
  }
  
  .search-bar {
    flex-direction: column;
  }
  
  .stats-bar {
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .drug-query-page {
    padding: var(--spacing-3);
  }
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .search-section {
    padding: var(--spacing-4);
  }
  
  .tables-container {
    padding: var(--spacing-4);
  }
  
  .stat-item {
    padding: var(--spacing-2) var(--spacing-3);
    font-size: var(--font-size-xs);
  }
}

@media (max-width: 480px) {
  .drug-query-page {
    padding: var(--spacing-2);
  }
  
  .page-title {
    font-size: 1.3rem;
  }
  
  .search-section,
  .tables-container {
    padding: var(--spacing-3);
    border-radius: var(--radius-lg);
  }
  
  .stats-bar {
    gap: var(--spacing-2);
  }
  
  .stat-item {
    padding: var(--spacing-1) var(--spacing-2);
    font-size: 11px;
  }
}
</style>
