
<template>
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
</template>

<script setup>
import { computed, onMounted } from 'vue';
import { BulbOutlined, DesktopOutlined } from '@ant-design/icons-vue';
import { useThemeStore } from '@/stores/themeStore';

/**
 * ================================================================================
 * 主题切换按钮组件
 * ================================================================================
 *
 * 功能：
 * - 显示当前主题图标（太阳/月亮/桌面）
 * - 点击切换主题
 * - 平滑过渡动画
 * - 无障碍支持（ARIA标签）
 *
 * 使用示例：
 * ```vue
 * <template>
 *   <ThemeToggle />
 * </template>
 *
 * <script setup>
 * import ThemeToggle from '@/components/ThemeToggle.vue';
 * <\/script>
 * ```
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
    BulbOutlined,
    DesktopOutlined
  };

  const iconName = themeStore.getThemeIcon();
  return iconMap[iconName] || BulbOutlined;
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
 * 主题切换按钮样式
 * ================================================================================
 */

.theme-toggle-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
  color: var(--text-inverse);
  background: transparent;
  border: 2px solid transparent;
}

.theme-toggle-btn:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 255, 255, 0.3);
  transform: scale(1.05);
}

.theme-toggle-btn:active {
  transform: scale(0.95);
}

.theme-icon {
  font-size: 1.25rem;
  transition: transform var(--transition-base);
}

/* 主题切换时的旋转动画 */
.theme-toggle-btn:hover .theme-icon {
  transform: rotate(15deg);
}

/* 深色模式下的样式调整 */
[data-theme="dark"] .theme-toggle-btn {
  color: var(--text-primary);
}

[data-theme="dark"] .theme-toggle-btn:hover {
  background: var(--primary-50); /* ✅ 修复：使用CSS变量 */
  border-color: var(--primary-100); /* ✅ 修复：使用CSS变量 */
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
    width: 36px;
    height: 36px;
  }

  .theme-icon {
    font-size: 1.1rem;
  }
}
</style>
