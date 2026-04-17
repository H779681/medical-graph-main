/**
 * 虚拟滚动组合式函数
 * 封装容器引用、行高、可见行计算、滚动事件处理等逻辑
 * 支持 ResizeObserver 动态更新可见行数
 */
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';

export function useVirtualScroll(options = {}) {
  const {
    rowHeight = 45,
    bufferSize = 5,
    containerHeight = 800,
    onContainerResize = null
  } = options;

  // 容器引用
  const containerRef = ref(null);

  // 可见行数（根据容器高度动态计算）
  const visibleCount = ref(Math.ceil(containerHeight / rowHeight) + bufferSize);

  // 滚动起始索引
  const startIndex = ref(0);

  // 内容偏移量（用于 translateY）
  const offset = computed(() => startIndex.value * rowHeight);

  // ResizeObserver 实例
  let resizeObserver = null;

  /**
   * 计算可见行数
   */
  const calculateVisibleCount = () => {
    if (containerRef.value) {
      const height = containerRef.value.clientHeight;
      visibleCount.value = Math.ceil(height / rowHeight) + bufferSize;
      if (onContainerResize) {
        onContainerResize(height);
      }
    }
  };

  /**
   * 处理滚动事件
   */
  const handleScroll = () => {
    if (!containerRef.value) return;
    const scrollTop = containerRef.value.scrollTop;
    startIndex.value = Math.floor(scrollTop / rowHeight);
  };

  /**
   * 重置滚动位置
   */
  const resetScroll = () => {
    startIndex.value = 0;
    if (containerRef.value) {
      containerRef.value.scrollTop = 0;
    }
  };

  /**
   * 获取可见项的切片范围
   */
  const getVisibleRange = (totalItems) => {
    const endIndex = Math.min(
      startIndex.value + visibleCount.value,
      totalItems
    );
    return {
      start: startIndex.value,
      end: endIndex
    };
  };

  /**
   * 计算总高度
   */
  const getTotalHeight = (totalItems) => totalItems * rowHeight;

  // 初始化 ResizeObserver
  onMounted(() => {
    if (containerRef.value && typeof ResizeObserver !== 'undefined') {
      resizeObserver = new ResizeObserver(() => {
        calculateVisibleCount();
      });
      resizeObserver.observe(containerRef.value);
    }
    calculateVisibleCount();
  });

  // 清理 ResizeObserver
  onUnmounted(() => {
    if (resizeObserver) {
      resizeObserver.disconnect();
      resizeObserver = null;
    }
  });

  return {
    containerRef,
    visibleCount,
    startIndex,
    offset,
    handleScroll,
    resetScroll,
    getVisibleRange,
    getTotalHeight,
    calculateVisibleCount
  };
}