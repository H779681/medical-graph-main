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
/* 页面样式 */
.drug-query-page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 24px;
}

.page-header {
  text-align: center;
  margin-bottom: 32px;
}

.page-title {
  font-size: 2rem;
  font-weight: 600;
  color: #1890ff;
  margin-bottom: 8px;
}

.title-icon {
  margin-right: 8px;
}

.page-subtitle {
  font-size: 14px;
  color: rgba(0, 0, 0, 0.45);
}

/* 搜索区域 */
.search-section {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  max-width: 1200px; /* 与表格容器保持一致 */
  margin-left: auto; /* 居中显示 */
  margin-right: auto; /* 居中显示 */
}

.search-bar {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
}

.search-input {
  flex: 1;
}

.stats-bar {
  display: flex;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
  flex-wrap: wrap;
}

.stat-item {
  padding: 8px 20px;
  background: #f5f5f5;
  border-radius: 20px;
  font-size: 14px;
  color: rgba(0, 0, 0, 0.65);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.3s ease;
  user-select: none;
  border: 2px solid transparent;
}

.stat-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 全部 - 蓝色 */
.stat-total {
  background: rgba(24, 144, 255, 0.1);
  color: #1890ff;
  border-color: rgba(24, 144, 255, 0.2);
}

.stat-total:hover {
  background: rgba(24, 144, 255, 0.15);
}

.stat-total.active {
  background: #1890ff;
  color: #fff;
  border-color: #1890ff;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.3);
}

/* 认证 - 绿色 */
.stat-approved {
  background: rgba(82, 196, 26, 0.1);
  color: #52c41a;
  border-color: rgba(82, 196, 26, 0.2);
}

.stat-approved:hover {
  background: rgba(82, 196, 26, 0.15);
}

.stat-approved.active {
  background: #52c41a;
  color: #fff;
  border-color: #52c41a;
  box-shadow: 0 2px 8px rgba(82, 196, 26, 0.3);
}

/* 实验 - 橙色 */
.stat-investigational {
  background: rgba(250, 173, 20, 0.1);
  color: #faad14;
  border-color: rgba(250, 173, 20, 0.2);
}

.stat-investigational:hover {
  background: rgba(250, 173, 20, 0.15);
}

.stat-investigational.active {
  background: #faad14;
  color: #fff;
  border-color: #faad14;
  box-shadow: 0 2px 8px rgba(250, 173, 20, 0.3);
}

/* 撤回 - 红色 */
.stat-withdrawn {
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
  border-color: rgba(255, 77, 79, 0.2);
}

.stat-withdrawn:hover {
  background: rgba(255, 77, 79, 0.15);
}

.stat-withdrawn.active {
  background: #ff4d4f;
  color: #fff;
  border-color: #ff4d4f;
  box-shadow: 0 2px 8px rgba(255, 77, 79, 0.3);
}

/* 加载和错误状态 */
.loading-state,
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  background: #fff;
  border-radius: 8px;
  margin-bottom: 24px;
}

.error-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.error-title {
  font-size: 18px;
  color: rgba(0, 0, 0, 0.85);
  margin-bottom: 8px;
}

.error-message {
  font-size: 14px;
  color: rgba(0, 0, 0, 0.45);
  margin-bottom: 16px;
}

.retry-button {
  margin-top: 8px;
}

/* 表格容器 */
.tables-container {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  overflow: visible;
  max-width: 1200px; /* 限制最大宽度 */
  margin: 0 auto; /* 居中显示 */
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .drug-query-page {
    padding: 16px;
  }
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .search-bar {
    flex-direction: column;
  }
  
  .stats-bar {
    flex-wrap: wrap;
  }
}

@media (max-width: 768px) {
  .drug-query-page {
    padding: 12px;
  }
  
  .page-title {
    font-size: 1.25rem;
  }
  
  .search-section {
    padding: 16px;
  }
  
  .tables-container {
    padding: 16px;
  }
}
</style>