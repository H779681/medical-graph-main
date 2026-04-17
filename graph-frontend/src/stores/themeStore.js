import { defineStore } from 'pinia';
import { ref, watch } from 'vue';

/**
 * ================================================================================
 * 主题管理 Store
 * ================================================================================
 * 
 * 功能：
 * - 管理浅色/深色主题切换
 * - 持久化用户偏好到 localStorage
 * - 支持自动检测系统主题偏好
 * - 提供平滑的主题切换过渡效果
 * 
 * 使用方法：
 * ```javascript
 * import { useThemeStore } from '@/stores/themeStore';
 * 
 * const themeStore = useThemeStore();
 * 
 * // 切换主题
 * themeStore.toggleTheme();
 * 
 * // 设置为浅色主题
 * themeStore.setTheme('light');
 * 
 * // 设置为深色主题
 * themeStore.setTheme('dark');
 * 
 * // 自动检测系统主题
 * themeStore.setTheme('auto');
 * 
 * // 获取当前主题
 * console.log(themeStore.currentTheme); // 'light' | 'dark'
 * ```
 */

export const useThemeStore = defineStore('theme', () => {
  // ===========================================================================
  // 状态定义
  // ===========================================================================
  
  /**
   * 用户选择的主题模式
   * - 'light': 强制浅色主题
   * - 'dark': 强制深色主题
   * - 'auto': 自动跟随系统偏好
   */
  const themeMode = ref('light');
  
  /**
   * 当前实际生效的主题（计算得出）
   */
  const currentTheme = ref('light');

  // ===========================================================================
  // 常量定义
  // ===========================================================================
  
  const THEME_STORAGE_KEY = 'medical-graph-theme';
  const DARK_THEME_CLASS = 'dark';
  const LIGHT_THEME_CLASS = 'light';

  // ===========================================================================
  // 核心方法
  // ===========================================================================

  /**
   * 初始化主题
   * 从 localStorage 读取用户偏好，如果没有则使用系统偏好
   */
  function initTheme() {
    const savedTheme = localStorage.getItem(THEME_STORAGE_KEY);
    
    if (savedTheme && ['light', 'dark', 'auto'].includes(savedTheme)) {
      themeMode.value = savedTheme;
    } else {
      // 默认使用自动模式
      themeMode.value = 'auto';
    }
    
    // 应用主题
    applyTheme();
  }

  /**
   * 应用主题到 DOM
   * 根据 themeMode 和系统偏好设置 data-theme 属性
   */
  function applyTheme() {
    let effectiveTheme = themeMode.value;
    
    // 如果是自动模式，检测系统偏好
    if (themeMode.value === 'auto') {
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      effectiveTheme = prefersDark ? 'dark' : 'light';
    }
    
    currentTheme.value = effectiveTheme;
    
    // 更新 HTML 元素的 data-theme 属性
    document.documentElement.setAttribute('data-theme', effectiveTheme);
    
    // 保存用户偏好
    localStorage.setItem(THEME_STORAGE_KEY, themeMode.value);
    
    console.log(`[Theme] 主题已切换为: ${effectiveTheme} (模式: ${themeMode.value})`);
  }

  /**
   * 切换主题（在 light 和 dark 之间切换）
   */
  function toggleTheme() {
    if (themeMode.value === 'light') {
      themeMode.value = 'dark';
    } else if (themeMode.value === 'dark') {
      themeMode.value = 'light';
    } else {
      // auto 模式下，切换到与当前相反的主题
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      themeMode.value = prefersDark ? 'light' : 'dark';
    }
    
    applyTheme();
  }

  /**
   * 设置主题模式
   * @param {'light' | 'dark' | 'auto'} mode - 主题模式
   */
  function setTheme(mode) {
    if (!['light', 'dark', 'auto'].includes(mode)) {
      console.warn(`[Theme] 无效的主题模式: ${mode}，应为 'light', 'dark' 或 'auto'`);
      return;
    }
    
    themeMode.value = mode;
    applyTheme();
  }

  /**
   * 获取主题显示名称
   * @returns {string} 主题的中文显示名称
   */
  function getThemeDisplayName() {
    const displayNames = {
      light: '浅色主题',
      dark: '深色主题',
      auto: '跟随系统'
    };
    
    return displayNames[themeMode.value] || '未知主题';
  }

  /**
   * 获取主题图标
   * @returns {string} 主题对应的图标名称（Ant Design Vue 图标）
   */
  function getThemeIcon() {
    if (themeMode.value === 'auto') {
      return 'DesktopOutlined';
    }
    // 使用 BulbOutlined 代表浅色主题，DesktopOutlined 代表深色主题
    return currentTheme.value === 'dark' ? 'DesktopOutlined' : 'BulbOutlined';
  }

  // ===========================================================================
  // 监听器
  // ===========================================================================

  /**
   * 监听系统主题变化
   * 当用户切换系统主题且当前为 auto 模式时，自动更新应用主题
   */
  if (typeof window !== 'undefined') {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    mediaQuery.addEventListener('change', (e) => {
      if (themeMode.value === 'auto') {
        applyTheme();
      }
    });
  }

  // ===========================================================================
  // 返回
  // ===========================================================================

  return {
    // 状态
    themeMode,
    currentTheme,
    
    // 方法
    initTheme,
    toggleTheme,
    setTheme,
    applyTheme,
    getThemeDisplayName,
    getThemeIcon,
  };
});
