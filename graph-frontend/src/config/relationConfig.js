// 关系类型配置 - 生物医学知识图谱核心关系

export const relationTypes = {
  ENCODES: {
    name: '编码',
    color: '#4FC3F7',  // 蓝色
    style: 'solid',
    arrow: true,
    sourceType: ['Gene'],
    targetType: ['Protein']
  },
  TARGETS: {
    name: '靶向',
    color: '#66BB6A',  // 绿色
    style: 'solid',
    arrow: true,
    sourceType: ['Drug'],
    targetType: ['Protein', 'Target']
  },
  TREATS: {
    name: '治疗',
    color: '#81C784',  // 浅绿
    style: 'dashed',
    arrow: true,
    sourceType: ['Drug'],
    targetType: ['Disease']
  },
  CAUSES: {
    name: '导致',
    color: '#E57373',  // 红色
    style: 'dashed',
    arrow: true,
    sourceType: ['Drug'],
    targetType: ['Disease']
  },
  ASSOCIATED_WITH: {
    name: '相关',
    color: '#FFB74D',  // 橙色
    style: 'dotted',
    arrow: false,
    sourceType: ['Disease'],
    targetType: ['Gene', 'Protein']
  },
  INTERACTS_WITH: {
    name: '相互作用',
    color: '#BA68C8',  // 紫色
    style: 'solid',
    arrow: false,
    sourceType: ['Protein'],
    targetType: ['Protein']
  },
  PARTICIPATES_IN: {
    name: '参与',
    color: '#9E9E9E',  // 灰色
    style: 'dashed',
    arrow: true,
    sourceType: ['Gene', 'Protein', 'Drug'],
    targetType: ['Pathway']
  },
  BIOMARKER_OF: {
    name: '生物标记物',
    color: '#E57373',  // 红色
    style: 'solid',
    arrow: true,
    sourceType: ['Gene', 'Protein'],
    targetType: ['Disease']
  }
}

// 关系类型选项列表
export const relationTypeOptions = Object.entries(relationTypes).map(([value, config]) => ({
  label: config.name,
  value
}))

// 获取关系类型中文名称
export function getRelationTypeName(type) {
  return relationTypes[type]?.name || type
}

// 获取关系类型颜色
export function getRelationTypeColor(type) {
  return relationTypes[type]?.color || '#999'
}

// 获取关系线型样式
export function getRelationTypeStyle(type) {
  const style = relationTypes[type]?.style || 'solid'
  if (style === 'dashed') return 'dashed'
  if (style === 'dotted') return 'dotted'
  return 'solid'
}

// 获取关系是否有箭头
export function hasRelationArrow(type) {
  return relationTypes[type]?.arrow || false
}

// 获取关系的dasharray值（用于SVG描边）
export function getRelationDashArray(type) {
  const style = relationTypes[type]?.style || 'solid'
  if (style === 'dashed') return '5,5'
  if (style === 'dotted') return '2,2'
  return 'none'
}