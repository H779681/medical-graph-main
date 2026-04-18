<template>
  <a-layout class="layout">
    <a-layout-header class="header">
      <div class="logo">医药知识图谱系统</div>
      <a-menu
        v-model:selectedKeys="selectedKeys"
        theme="dark"
        mode="horizontal"
        :style="{ lineHeight: '64px' }"
      >
        <a-menu-item key="home">
          <router-link to="/">首页</router-link>
        </a-menu-item>
        <a-menu-item key="bio-graph">
          <router-link to="/bio-graph">生物医学图谱</router-link>
        </a-menu-item>
        
        <!-- 知识图谱管理下拉菜单 -->
        <a-sub-menu key="knowledge-management">
          <template #title>知识图谱管理</template>
          <a-menu-item key="ner">
            <router-link to="/knowledge/ner">实体识别</router-link>
          </a-menu-item>
          <a-menu-item key="relation-extraction">
            <router-link to="/knowledge/relation-extraction">关系抽取</router-link>
          </a-menu-item>
          <a-menu-item key="knowledge-update">
            <router-link to="/knowledge/update">知识更新</router-link>
          </a-menu-item>
        </a-sub-menu>
        
        <a-menu-item key="drug-query">
          <router-link to="/drug-query">药物查询</router-link>
        </a-menu-item>
        <a-menu-item key="drug-interaction">
          <router-link to="/drug-interaction">交互预测</router-link>
        </a-menu-item>
        <a-menu-item key="gene-expression">
          <router-link to="/gene-expression">基因分析</router-link>
        </a-menu-item>
        <a-menu-item key="pdb">
          <router-link to="/pdb">PDB解析</router-link>
        </a-menu-item>
        <a-menu-item key="about">
          <router-link to="/about">关于我们</router-link>
        </a-menu-item>
        <a-menu-item key="contact">
          <router-link to="/contact">联系我们</router-link>
        </a-menu-item>
      </a-menu>

      <!-- 主题切换按钮 -->
      <div class="theme-toggle-container">
        <ThemeToggle />
      </div>
    </a-layout-header>
    <a-layout-content class="content">
      <router-view></router-view>
    </a-layout-content>
    <a-layout-footer class="footer">
      医药知识图谱系统 ©2024 Created by Your Company
    </a-layout-footer>
  </a-layout>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import ThemeToggle from '@/components/ThemeToggle.vue'
import { useThemeStore } from '@/stores/themeStore'

const route = useRoute()
const selectedKeys = ref(['home'])
const themeStore = useThemeStore()

// 监听路由变化，更新导航栏选中状态
watch(
  () => route.path,
  (newPath) => {
    // 根据路径设置选中的菜单项
    const pathMap = {
      '/': 'home',
      '/bio-graph': 'bio-graph',
      '/knowledge/ner': 'ner',
      '/knowledge/relation-extraction': 'relation-extraction',
      '/knowledge/update': 'knowledge-update',
      '/drug-query': 'drug-query',
      '/drug-interaction': 'drug-interaction',
      '/gene-expression': 'gene-expression',
      '/pdb': 'pdb',
      '/about': 'about',
      '/contact': 'contact'
    }
    selectedKeys.value = [pathMap[newPath] || 'home']
  },
  { immediate: true }
)

// 组件挂载时初始化主题
onMounted(() => {
  themeStore.initTheme()
})
</script>

<style scoped>
.layout {
  min-height: 100vh;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-light) 50%, var(--accent-color) 100%);
  box-shadow: var(--shadow-medical);
  position: relative;
}

.logo {
  color: white;
  font-size: 20px;
  font-weight: bold;
  margin-right: 24px;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
  letter-spacing: 0.5px;
  flex-shrink: 0;
}

/* 主题切换按钮容器 */
.theme-toggle-container {
  margin-left: auto;
  display: flex;
  align-items: center;
}

.content {
  background: var(--bg-primary);
  min-height: calc(100vh - 64px - 70px);
  transition: background-color var(--transition-base);
}

.footer {
  text-align: center;
  background: var(--bg-secondary);
  padding: 24px 50px;
  border-top: 1px solid var(--medical-gray);
  color: var(--text-primary);
  font-size: var(--font-size-sm);
  transition: all var(--transition-base);
}

:deep(.ant-menu-item a) {
  color: #FFFFFF !important;  /* 强制使用纯白色，确保在深色菜单背景上可读 */
  opacity: 0.9;
  font-weight: 500;
  transition: all var(--transition-fast);
}

:deep(.ant-menu-item:hover a) {
  color: #FFFFFF !important;
  opacity: 1;
  background: rgba(255, 255, 255, 0.15);
  border-radius: var(--radius-sm);
}

:deep(.ant-menu-item-selected a) {
  color: #FFFFFF !important;
  font-weight: 600;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .header {
    padding: 0 16px;
  }

  .logo {
    font-size: 18px;
    margin-right: 16px;
  }
}

@media (max-width: 768px) {
  .logo {
    font-size: 16px;
  }

  .footer {
    padding: 16px 24px;
    font-size: var(--font-size-xs);
  }
}
</style>