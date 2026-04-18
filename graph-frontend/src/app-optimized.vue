<template>
  <a-layout class="layout">
    <a-layout-header class="header">
      <div class="logo-container">
        <div class="logo-icon">
          <ExperimentOutlined />
        </div>
        <div class="logo-text">
          <h1>医药知识图谱系统</h1>
          <p class="logo-subtitle">智能医药数据分析平台</p>
        </div>
      </div>

      <a-menu
        v-model:selectedKeys="selectedKeys"
        theme="dark"
        mode="horizontal"
        :style="{ lineHeight: '64px' }"
        class="main-menu"
      >
        <a-menu-item key="home">
          <router-link to="/">首页</router-link>
        </a-menu-item>
        <a-menu-item key="entity">
          <router-link to="/entity">实体识别</router-link>
        </a-menu-item>
        <a-menu-item key="relation">
          <router-link to="/relation">关系抽取</router-link>
        </a-menu-item>
        <a-menu-item key="knowledge">
          <router-link to="/knowledge">知识更新</router-link>
        </a-menu-item>
        <a-menu-item key="graph">
          <router-link to="/graph">知识图谱</router-link>
        </a-menu-item>
        <a-menu-item key="pdb">
          <router-link to="/pdb">PDB解析</router-link>
        </a-menu-item>
        <a-menu-item key="drug-query">
          <router-link to="/drug-query">药物查询</router-link>
        </a-menu-item>
        <a-menu-item key="drug-interaction">
          <router-link to="/drug-interaction">交互预测</router-link>
        </a-menu-item>
        <a-menu-item key="gene-expression">
          <router-link to="/gene-expression">基因分析</router-link>
        </a-menu-item>
        <a-menu-item key="about">
          <router-link to="/about">关于我们</router-link>
        </a-menu-item>
        <a-menu-item key="contact">
          <router-link to="/contact">联系我们</router-link>
        </a-menu-item>
      </a-menu>

      <!-- 右侧功能区 -->
      <div class="header-actions">
        <!-- 主题切换按钮 -->
        <ThemeToggle />

        <!-- 用户菜单 -->
        <a-dropdown placement="bottomRight">
          <a-avatar :size="36" class="user-avatar">
            <template #icon><UserOutlined /></template>
          </a-avatar>
          <template #overlay>
            <a-menu>
              <a-menu-item key="profile">
                <UserOutlined /> 个人中心
              </a-menu-item>
              <a-menu-item key="settings">
                <SettingOutlined /> 设置
              </a-menu-item>
              <a-menu-divider />
              <a-menu-item key="logout">
                <LogoutOutlined /> 退出登录
              </a-menu-item>
            </a-menu>
          </template>
        </a-dropdown>
      </div>
    </a-layout-header>

    <a-layout-content class="content">
      <div class="content-wrapper">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </a-layout-content>

    <a-layout-footer class="footer">
      <div class="footer-content">
        <div class="footer-left">
          <div class="footer-logo">
            <ExperimentOutlined /> 医药知识图谱系统
          </div>
          <p class="footer-copyright">©2024 Created by Your Company. All rights reserved.</p>
        </div>
        <div class="footer-right">
          <div class="footer-links">
            <a href="/about">关于我们</a>
            <a href="/contact">联系我们</a>
            <a href="/privacy">隐私政策</a>
            <a href="/terms">使用条款</a>
          </div>
        </div>
      </div>
    </a-layout-footer>
  </a-layout>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import ThemeToggle from '@/components/ThemeToggle-optimized.vue'
import {
  ExperimentOutlined,
  UserOutlined,
  SettingOutlined,
  LogoutOutlined
} from '@ant-design/icons-vue'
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
      '/entity': 'entity',
      '/relation': 'relation',
      '/knowledge': 'knowledge',
      '/graph': 'graph',
      '/pdb': 'pdb',
      '/drug-query': 'drug-query',
      '/drug-interaction': 'drug-interaction',
      '/gene-expression': 'gene-expression',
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
/**
 * ================================================================================
 * 主应用布局样式（优化版）
 * ================================================================================
 */

.layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 25%, var(--primary-light) 50%, var(--accent-color) 75%, var(--accent-light) 100%);
  background-size: 400% 400%;
  animation: gradientShift 15s ease infinite;
  box-shadow: var(--shadow-medical);
  position: relative;
  z-index: 100;
}

@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.logo-container {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.logo-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.2);
  border-radius: var(--radius-lg);
  margin-right: 16px;
  transition: all var(--transition-base);
}

.logo-icon:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.05);
}

.logo-icon :deep(.anticon) {
  font-size: 24px;
  color: white;
}

.logo-text h1 {
  color: white;
  font-size: 20px;
  font-weight: bold;
  margin: 0;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
  letter-spacing: 0.5px;
}

.logo-subtitle {
  color: rgba(255, 255, 255, 0.8);
  font-size: 12px;
  margin: 0;
}

.main-menu {
  flex-grow: 1;
  margin: 0 24px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-avatar {
  cursor: pointer;
  transition: all var(--transition-base);
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.user-avatar:hover {
  transform: scale(1.05);
  border-color: rgba(255, 255, 255, 0.6);
}

.content {
  flex-grow: 1;
  background: var(--bg-primary);
  transition: background-color var(--transition-base);
}

.content-wrapper {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
}

/* 页面切换动画 */
.page-fade-enter-active,
.page-fade-leave-active {
  transition: opacity var(--transition-base);
}

.page-fade-enter-from,
.page-fade-leave-to {
  opacity: 0;
}

.footer {
  background: var(--bg-secondary);
  padding: 24px 50px;
  border-top: 1px solid var(--medical-gray);
  color: var(--text-primary);
  font-size: var(--font-size-sm);
  transition: all var(--transition-base);
}

.footer-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1400px;
  margin: 0 auto;
}

.footer-logo {
  display: flex;
  align-items: center;
  font-weight: bold;
  color: var(--primary-color);
  margin-bottom: 8px;
}

.footer-logo :deep(.anticon) {
  margin-right: 8px;
}

.footer-copyright {
  margin: 0;
  color: var(--text-secondary);
}

.footer-links {
  display: flex;
  gap: 16px;
}

.footer-links a {
  color: var(--text-secondary);
  text-decoration: none;
  transition: color var(--transition-fast);
}

.footer-links a:hover {
  color: var(--primary-color);
}

/* 深色模式适配 */
[data-theme="dark"] .header {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 25%, var(--primary-light) 50%, var(--accent-color) 75%, var(--accent-light) 100%);
}

[data-theme="dark"] .content {
  background: var(--bg-primary);
}

[data-theme="dark"] .footer {
  background: var(--bg-secondary);
  border-top-color: var(--border-medium);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .header {
    padding: 0 16px;
  }

  .logo-text h1 {
    font-size: 18px;
  }

  .main-menu {
    margin: 0 16px;
  }

  .content-wrapper {
    padding: 16px;
  }

  .footer-content {
    flex-direction: column;
    text-align: center;
    gap: 16px;
  }

  .footer-links {
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .logo-icon {
    width: 40px;
    height: 40px;
  }

  .logo-icon :deep(.anticon) {
    font-size: 20px;
  }

  .logo-text h1 {
    font-size: 16px;
  }

  .header {
    padding: 0 12px;
  }

  .main-menu {
    display: none;
  }

  .header-actions {
    gap: 8px;
  }

  .user-avatar {
    width: 32px;
    height: 32px;
  }

  .footer {
    padding: 16px 24px;
  }

  .footer-logo {
    justify-content: center;
  }
}

/* 移动端菜单按钮 */
@media (max-width: 768px) {
  .mobile-menu-btn {
    display: block;
    margin-right: 12px;
  }
}

@media (min-width: 769px) {
  .mobile-menu-btn {
    display: none;
  }
}
</style>
