// 关系类型中文名称映射
export const relationTypeMap = {
  'has_symptom': '有症状',
  'acompany_with': '并发症',
  'belongs_to': '属于',
  'common_drug': '常用药',
  'recommand_drug': '推荐用药',
  'recommand_eat': '推荐食用',
  'need_check': '需要检查',
  'no_eat': '忌食',
  'do_eat': '宜食'
}

// 关系类型颜色映射
export const relationColorMap = {
  'has_symptom': 'orange',
  'acompany_with': 'purple',
  'belongs_to': 'purple',
  'common_drug': 'gold',
  'recommand_drug': 'volcano',
  'recommand_eat': 'lime',
  'need_check': 'geekblue',
  'no_eat': 'red',
  'do_eat': 'green'
}

// 关系类型选项列表
export const relationTypeOptions = Object.entries(relationTypeMap).map(([value, label]) => ({
  label,
  value
}))

// 获取关系类型中文名称
export const getRelationTypeName = (type) => {
  return relationTypeMap[type] || type
}

// 获取关系类型颜色
export const getRelationTypeColor = (type) => {
  return relationColorMap[type] || 'default'
} 