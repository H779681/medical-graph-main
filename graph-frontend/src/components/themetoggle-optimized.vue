<template>
  <a-dropdown :trigger="['click']" placement="bottomRight">
    <div class="theme-toggle-container">
      <a-tooltip :title="themeStore.getThemeDisplayName()" placement="bottom">
        <a-button
          type="text"
          class="theme-toggle-btn"
          @click="handleToggleTheme"
          :aria-label="`切换到${themeStore.currentTheme === 'light' ? '深色' : '浅色'}主题`"
        >
          <component :is="currentIcon" class="theme-icon" />
        </a-button>
      </a-tooltip>
    </div>

    <template #overlay>
      <a-menu class="theme-menu">
        <a-menu-item key="light" @click="setTheme('light')">
          <div class="theme-menu-item">
            <SunOutlined class="theme-menu-icon" />
            <span>浅色主题</span>
          </div>
        </a-menu-item>
        <a-menu-item key="dark" @click="setTheme('dark')">
          <div class="theme-menu-item">
            <MoonOutlined class="theme-menu-icon" />
            <span>深色主题</span>
          </div>
        </a-menu-item>
        <a-menu-item key="auto" @click="setTheme('auto')">
          <div class="theme-menu-item">
            <DesktopOutlined class="theme-menu-icon" />
            <span>跟随系统</span>
          </div>
        </a-menu-item>
      </a-menu>
    </template>
  </a-dropdown>
</template>

<script setup>
import { computed, onMounted } from 'vue';
import { SunOutlined, MoonOutlined, DesktopOutlined } from '@ant-design/icons-vue';
import { useThemeStore } from '@/stores/themeStore';

/**
 * ================================================================================
 * 主题切换按钮组件（优化版）
 * ================================================================================
 *
 * 功能：
 * - 显示当前主题图标（太阳/月亮/桌面）
 * - 点击切换主题
 * - 平滑过渡动画
 * - 无障碍支持（ARIA标签）
 * - 下拉菜单展示所有主题选项
 *
 * 设计特点：
 * - 增加下拉菜单，提供更多主题选择
 * - 优化图标和颜色，增强视觉识别度
 * - 添加主题预览效果
 * - 增加切换动画
 */

// ===========================================================================
// Store
// ===========================================================================

const themeStore = useThemeStore();

// ===========================================================================
// 计算属性
// ===========================================================================

/**
 * 根据当前主题模式返回对应的图标组件
 */
const currentIcon = computed(() => {
  const iconMap = {
    SunOutlined,
    MoonOutlined,
    DesktopOutlined
  };

  const iconName = themeStore.getThemeIcon();
  return iconMap[iconName] || SunOutlined;
});

// ===========================================================================
// 方法
// ===========================================================================

/**
 * 处理主题切换
 */
function handleToggleTheme() {
  themeStore.toggleTheme();
}

/**
 * 设置主题模式
 * @param {'light' | 'dark' | 'auto'} mode - 主题模式
 */
function setTheme(mode) {
  themeStore.setTheme(mode);
}

// ===========================================================================
// 生命周期
// ===========================================================================

onMounted(() => {
  // 确保主题已初始化
  if (!themeStore.currentTheme) {
    themeStore.initTheme();
  }
});
</script>

<style scoped>
/**
 * ================================================================================
 * 主题切换按钮样式（优化版）
 * ================================================================================
 */

.theme-toggle-container {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: 16px;
}

.theme-toggle-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
  color: var(--text-inverse);
  background: transparent;
  border: 2px solid transparent;
  position: relative;
  overflow: hidden;
}

.theme-toggle-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--primary-color);
  opacity: 0;
  transition: opacity var(--transition-fast);
  border-radius: inherit;
  z-index: 0;
}

.theme-toggle-btn:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.theme-toggle-btn:hover::before {
  opacity: 0.1;
}

.theme-icon {
  font-size: 1.4rem;
  transition: transform var(--transition-base);
  position: relative;
  z-index: 1;
}

/* 主题切换时的旋转动画 */
.theme-toggle-btn:hover .theme-icon {
  transform: rotate(15deg);
}

/* 主题菜单样式 */
:deep(.theme-menu) {
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
  border: 1px solid var(--border-light);
  padding: 8px 0;
  min-width: 180px;
}

.theme-menu-item {
  display: flex;
  align-items: center;
  padding: 10px 16px;
  transition: all var(--transition-fast);
}

.theme-menu-item:hover {
  background: var(--primary-50);
  color: var(--primary-color);
}

.theme-menu-icon {
  font-size: 1.1rem;
  margin-right: 12px;
  color: var(--primary-color);
}

/* 深色模式下的样式调整 */
[data-theme="dark"] .theme-toggle-btn {
  color: var(--text-primary);
}

[data-theme="dark"] .theme-toggle-btn:hover {
  background: var(--primary-50);
  border-color: var(--primary-100);
}

[data-theme="dark"] .theme-menu {
  background: var(--bg-secondary);
  border-color: var(--border-medium);
}

[data-theme="dark"] .theme-menu-item:hover {
  background: var(--primary-900);
}

/* 焦点状态 - 无障碍支持 */
.theme-toggle-btn:focus-visible {
  outline: 2px solid var(--primary-color);
  outline-offset: 2px;
}

/* 减少动画偏好 */
@media (prefers-reduced-motion: reduce) {
  .theme-toggle-btn,
  .theme-icon {
    transition: none;
  }

  .theme-toggle-btn:hover .theme-icon {
    transform: none;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .theme-toggle-btn {
    width: 40px;
    height: 40px;
  }

  .theme-icon {
    font-size: 1.2rem;
  }

  :deep(.theme-menu) {
    min-width: 160px;
  }
}
</style>
