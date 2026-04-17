/**
 * 防抖组合式函数
 * 用于搜索输入等高频触发场景，避免频繁计算
 */
import { ref } from 'vue';

export function useDebounce(fn, delay = 300) {
  const timer = ref(null);

  const debouncedFn = (...args) => {
    if (timer.value) {
      clearTimeout(timer.value);
    }
    timer.value = setTimeout(() => {
      fn(...args);
      timer.value = null;
    }, delay);
  };

  const cancel = () => {
    if (timer.value) {
      clearTimeout(timer.value);
      timer.value = null;
    }
  };

  return { debouncedFn, cancel };
}