/**
 * 药物数据组合式函数
 * 封装 CSV 数据加载、解析、反向索引构建、搜索过滤和分类逻辑
 */
import { ref, computed, watch } from 'vue';
import Papa from 'papaparse';

/**
 * 药物分类类型
 * @typedef {'approved' | 'investigational' | 'withdrawn'} DrugType
 */

export function useDrugData() {
  // 原始数据
  const drugs = ref([]);

  // 过滤后的数据
  const filteredDrugs = ref([]);

  // 分类后的药物数据（使用 ref 而非 computed，避免频繁求值）
  const categorizedDrugs = ref({
    approved: [],
    investigational: [],
    withdrawn: []
  });

  // 搜索关键词
  const searchTerm = ref('');

  // 加载状态
  const loading = ref(true);

  // 错误信息
  const error = ref(null);

  // 反向索引：疾病/分类 -> 药物数组
  const diseaseIndex = ref(new Map());

  /**
   * 构建反向索引
   * 在数据加载完成后调用，加速搜索过滤
   */
  const buildIndex = () => {
    const index = new Map();

    drugs.value.forEach(drug => {
      // 从 indication 和 therapeutic_categories 构建索引
      const diseaseTerms = [];

      if (drug.indication) {
        diseaseTerms.push(...drug.indication.toLowerCase().split(/[,;]/).map(s => s.trim()));
      }
      if (drug.therapeutic_categories) {
        diseaseTerms.push(...drug.therapeutic_categories.toLowerCase().split(/[,;]/).map(s => s.trim()));
      }

      // 为每个疾病词条建立索引
      diseaseTerms.forEach(term => {
        if (term && term.length > 1) {
          if (!index.has(term)) {
            index.set(term, []);
          }
          index.get(term).push(drug);
        }
      });
    });

    diseaseIndex.value = index;
  };

  /**
   * 根据药物分组分类药物
   * @param {Object} drug - 药物对象
   * @returns {DrugType} 药物类型
   */
  const categorizeDrug = (drug) => {
    if (!drug.groups) return 'investigational';

    const groups = Array.isArray(drug.groups) ? drug.groups : [drug.groups];
    const hasWithdrawn = groups.includes('withdrawn');
    const hasApproved = groups.includes('approved');

    if (hasWithdrawn) {
      return 'withdrawn';
    } else if (hasApproved) {
      return 'approved';
    } else {
      return 'investigational';
    }
  };

  /**
   * 过滤并分类药物
   * 使用反向索引实现 O(1) 复杂度的查找
   */
  const filterAndCategorize = () => {
    const term = searchTerm.value.trim().toLowerCase();

    // 无搜索词时，返回全部数据
    if (!term) {
      filteredDrugs.value = [...drugs.value];
    } else {
      // 使用反向索引查找匹配的药物
      const matchedDrugs = new Set();

      // 1. 精确匹配索引中的词条
      diseaseIndex.value.forEach((drugList, indexTerm) => {
        if (indexTerm.includes(term)) {
          drugList.forEach(drug => matchedDrugs.add(drug));
        }
      });

      // 2. 同时保留原有的模糊匹配作为补充（处理索引未覆盖的情况）
      drugs.value.forEach(drug => {
        const indication = drug.indication?.toLowerCase() || '';
        const categories = drug.therapeutic_categories?.toLowerCase() || '';

        if (indication.includes(term) || categories.includes(term)) {
          matchedDrugs.add(drug);
        }
      });

      filteredDrugs.value = Array.from(matchedDrugs);
    }

    // 直接在 filterDrugs 内部分类，避免 computed 频繁求值
    const categorized = {
      approved: [],
      investigational: [],
      withdrawn: []
    };

    filteredDrugs.value.forEach(drug => {
      const type = categorizeDrug(drug);
      categorized[type].push(drug);
    });

    categorizedDrugs.value = categorized;
  };

  /**
   * 加载 CSV 数据
   */
  const loadData = async () => {
    try {
      loading.value = true;
      error.value = null;

      const response = await fetch('/drug/drugbank_data.csv');
      if (!response.ok) throw new Error('文件加载失败');

      const csvData = await response.text();

      Papa.parse(csvData, {
        header: true,
        skipEmptyLines: true,
        complete: (results) => {
          if (results.data && results.data.length > 0) {
            drugs.value = results.data;
            filteredDrugs.value = [...results.data];

            // 构建反向索引
            buildIndex();

            // 初始分类
            filterAndCategorize();
          }
          loading.value = false;
        },
        error: (err) => {
          throw new Error('CSV解析错误: ' + err.message);
        }
      });
    } catch (err) {
      error.value = err.message;
      loading.value = false;
    }
  };

  /**
   * 设置搜索词（带防抖）
   */
  const setSearchTerm = (term) => {
    searchTerm.value = term;
    filterAndCategorize();
  };

  /**
   * 格式化单元格内容
   */
  const formatCellContent = (content) => {
    if (!content) return '';
    return content.split(',').join('<br>');
  };

  // 计算属性：用于模板中的便捷访问
  const approvedDrugs = computed(() => categorizedDrugs.value.approved);
  const investigationalDrugs = computed(() => categorizedDrugs.value.investigational);
  const withdrawnDrugs = computed(() => categorizedDrugs.value.withdrawn);

  // 总计过滤后的药物数量
  const totalFilteredCount = computed(() => filteredDrugs.value.length);

  return {
    // 原始和过滤数据
    drugs,
    filteredDrugs,

    // 分类后的药物
    categorizedDrugs,
    approvedDrugs,
    investigationalDrugs,
    withdrawnDrugs,

    // 搜索
    searchTerm,
    setSearchTerm,

    // 状态
    loading,
    error,

    // 方法
    loadData,
    filterAndCategorize,
    formatCellContent,

    // 统计
    totalFilteredCount
  };
}