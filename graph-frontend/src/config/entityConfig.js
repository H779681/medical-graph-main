// 实体类型配置 - 生物医学知识发现平台核心实体
export const entityTypes = {
  Disease: {
    name: '疾病',
    color: '#E57373', // 红色
    shape: 'circle',
    size: 25
  },
  Drug: {
    name: '药物',
    color: '#66BB6A', // 绿色
    shape: 'rect',
    size: 22
  },
  Gene: {
    name: '基因',
    color: '#4FC3F7', // 蓝色
    shape: 'diamond',
    size: 20
  },
  Protein: {
    name: '蛋白质',
    color: '#FFB74D', // 橙色
    shape: 'triangle',
    size: 20
  },
  Target: {
    name: '靶点',
    color: '#BA68C8', // 紫色
    shape: 'star',
    size: 18
  }
}

// 关系类型配置 - 生物医学核心关系示例
export const relationTypes = {
  treats: {
    name: '治疗',
    color: '#66BB6A',
    sourceType: ['Drug'],
    targetType: ['Disease']
  },
  targets: {
    name: '靶向',
    color: '#BA68C8',
    sourceType: ['Drug'],
    targetType: ['Target']
  },
  associated_with: {
    name: '关联',
    color: '#E57373',
    sourceType: ['Gene'],
    targetType: ['Disease']
  },
  encodes: {
    name: '编码',
    color: '#FFB74D',
    sourceType: ['Gene'],
    targetType: ['Protein']
  },
  interacts_with: {
    name: '相互作用',
    color: '#4FC3F7',
    sourceType: ['Protein'],
    targetType: ['Protein']
  }
}

// 获取实体类型中文名称
export const getEntityTypeName = (type) => {
  return entityTypes[type]?.name || type
}

// 获取实体类型颜色
export const getEntityTypeColor = (type) => {
  return entityTypes[type]?.color || '#999'
}

// 获取实体类型形状
export const getEntityTypeShape = (type) => {
  return entityTypes[type]?.shape || 'circle'
}

// 获取实体类型大小
export const getEntityTypeSize = (type) => {
  return entityTypes[type]?.size || 20
}

// 获取关系类型名称
export const getRelationTypeName = (type) => {
  return relationTypes[type]?.name || type
}

// 获取关系类型颜色
export const getRelationTypeColor = (type) => {
  return relationTypes[type]?.color || '#999'
}

// 获取关系类型的源实体类型
export const getRelationSourceTypes = (type) => {
  return relationTypes[type]?.sourceType || []
}

// 获取关系类型的目标实体类型
export const getRelationTargetTypes = (type) => {
  return relationTypes[type]?.targetType || []
}