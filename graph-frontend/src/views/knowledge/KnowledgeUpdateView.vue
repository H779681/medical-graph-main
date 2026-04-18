<template>
  <div class="knowledge-management-container">
    <a-page-header
      title="知识更新"
      sub-title="手动添加、编辑或删除知识图谱中的节点和关系"
      style="background: var(--bg-primary); padding: 24px;"
    />

    <a-row :gutter="[24, 24]" style="padding: 0 24px 24px;">
      <!-- 左侧：添加/编辑表单 -->
      <a-col :xs="24" :lg="10">
        <!-- 添加节点表单 -->
        <a-card title="添加新节点" :bordered="false" style="margin-bottom: 24px;">
          <a-form :model="nodeForm" layout="vertical" @finish="handleAddNode">
            <a-form-item label="节点名称" name="name" :rules="[{ required: true, message: '请输入节点名称' }]">
              <a-input v-model:value="nodeForm.name" placeholder="例如：阿司匹林、糖尿病" />
            </a-form-item>
            
            <a-form-item label="节点类型" name="type" :rules="[{ required: true, message: '请选择节点类型' }]">
              <a-select v-model:value="nodeForm.type" placeholder="选择实体类型">
                <a-select-option value="Drug">药物 (Drug)</a-select-option>
                <a-select-option value="Disease">疾病 (Disease)</a-select-option>
                <a-select-option value="Gene">基因 (Gene)</a-select-option>
                <a-select-option value="Protein">蛋白质 (Protein)</a-select-option>
                <a-select-option value="Symptom">症状 (Symptom)</a-select-option>
              </a-select>
            </a-form-item>
            
            <a-form-item label="描述信息" name="description">
              <a-textarea 
                v-model:value="nodeForm.description" 
                placeholder="可选：节点的详细描述"
                :rows="3"
              />
            </a-form-item>
            
            <a-form-item>
              <a-button type="primary" html-type="submit" block :loading="addingNode">
                <template #icon><PlusOutlined /></template>
                添加节点
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>

        <!-- 添加关系表单 -->
        <a-card title="添加新关系" :bordered="false">
          <a-form :model="relationForm" layout="vertical" @finish="handleAddRelation">
            <a-form-item label="起始节点名称" name="sourceName" :rules="[{ required: true, message: '请输入起始节点' }]">
              <a-input v-model:value="relationForm.sourceName" placeholder="例如：阿司匹林" />
            </a-form-item>
            
            <a-form-item label="关系类型" name="relationType" :rules="[{ required: true, message: '请选择关系类型' }]">
              <a-select v-model:value="relationForm.relationType" placeholder="选择关系类型">
                <a-select-option value="TREATS">TREATS (治疗)</a-select-option>
                <a-select-option value="CAUSES">CAUSES (导致)</a-select-option>
                <a-select-option value="ASSOCIATED_WITH">ASSOCIATED_WITH (相关)</a-select-option>
                <a-select-option value="TARGETS">TARGETS (靶向)</a-select-option>
                <a-select-option value="ENCODES">ENCODES (编码)</a-select-option>
                <a-select-option value="INTERACTS_WITH">INTERACTS_WITH (相互作用)</a-select-option>
              </a-select>
            </a-form-item>
            
            <a-form-item label="目标节点名称" name="targetName" :rules="[{ required: true, message: '请输入目标节点' }]">
              <a-input v-model:value="relationForm.targetName" placeholder="例如：头痛" />
            </a-form-item>
            
            <a-form-item>
              <a-button type="primary" html-type="submit" block :loading="addingRelation">
                <template #icon><LinkOutlined /></template>
                添加关系
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>
      </a-col>

      <!-- 右侧：现有数据列表 -->
      <a-col :xs="24" :lg="14">
        <a-card title="知识图谱数据管理" :bordered="false">
          <a-tabs v-model:activeKey="activeTab" size="large">
            <!-- 节点列表 -->
            <a-tab-pane key="nodes" tab="节点管理">
              <a-space style="margin-bottom: 16px;">
                <a-input-search
                  v-model:value="nodeSearchText"
                  placeholder="搜索节点名称"
                  allow-clear
                  @search="filterNodes"
                  style="width: 300px;"
                />
                <a-button @click="refreshData">
                  <template #icon><ReloadOutlined /></template>
                  刷新
                </a-button>
              </a-space>
              
              <a-table 
                :columns="nodeColumns" 
                :data-source="filteredNodes" 
                bordered 
                row-key="id"
                :pagination="{ pageSize: 10, showSizeChanger: true }"
                :loading="loading"
              >
                <template #bodyCell="{ column, record }">
                  <template v-if="column.key === 'type'">
                    <a-tag :color="getNodeTypeColor(record.type)">{{ record.type }}</a-tag>
                  </template>
                  <template v-if="column.key === 'action'">
                    <a-popconfirm
                      title="确定删除此节点吗？"
                      ok-text="确定"
                      cancel-text="取消"
                      @confirm="removeNode(record)"
                    >
                      <a-button type="link" danger size="small">删除</a-button>
                    </a-popconfirm>
                  </template>
                </template>
              </a-table>
            </a-tab-pane>

            <!-- 关系列表 -->
            <a-tab-pane key="relations" tab="关系管理">
              <a-space style="margin-bottom: 16px;">
                <a-input-search
                  v-model:value="relationSearchText"
                  placeholder="搜索关系"
                  allow-clear
                  @search="filterRelations"
                  style="width: 300px;"
                />
                <a-button @click="refreshData">
                  <template #icon><ReloadOutlined /></template>
                  刷新
                </a-button>
              </a-space>
              
              <a-table 
                :columns="relationColumns" 
                :data-source="filteredRelations" 
                bordered 
                row-key="id"
                :pagination="{ pageSize: 10, showSizeChanger: true }"
                :loading="loading"
              >
                <template #bodyCell="{ column, record }">
                  <template v-if="column.key === 'type'">
                    <a-tag :color="getRelationTypeColor(record.type)">{{ record.type }}</a-tag>
                  </template>
                  <template v-if="column.key === 'action'">
                    <a-popconfirm
                      title="确定删除此关系吗？"
                      ok-text="确定"
                      cancel-text="取消"
                      @confirm="removeRelation(record)"
                    >
                      <a-button type="link" danger size="small">删除</a-button>
                    </a-popconfirm>
                  </template>
                </template>
              </a-table>
            </a-tab-pane>
          </a-tabs>
        </a-card>
      </a-col>
    </a-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { PlusOutlined, LinkOutlined, ReloadOutlined } from '@ant-design/icons-vue'
import axios from 'axios'

const activeTab = ref('nodes')
const loading = ref(false)
const addingNode = ref(false)
const addingRelation = ref(false)

// 表单数据
const nodeForm = reactive({
  name: '',
  type: '',
  description: ''
})

const relationForm = reactive({
  sourceName: '',
  relationType: '',
  targetName: ''
})

// 数据列表
const allNodes = ref([])
const allRelations = ref([])
const nodeSearchText = ref('')
const relationSearchText = ref('')

// 过滤后的数据
const filteredNodes = computed(() => {
  if (!nodeSearchText.value) return allNodes.value
  return allNodes.value.filter(node => 
    node.name.toLowerCase().includes(nodeSearchText.value.toLowerCase())
  )
})

const filteredRelations = computed(() => {
  if (!relationSearchText.value) return allRelations.value
  return allRelations.value.filter(rel => 
    rel.source.toLowerCase().includes(relationSearchText.value.toLowerCase()) ||
    rel.target.toLowerCase().includes(relationSearchText.value.toLowerCase()) ||
    rel.type.toLowerCase().includes(relationSearchText.value.toLowerCase())
  )
})

// 表格列定义
const nodeColumns = [
  { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
  { title: '名称', dataIndex: 'name', key: 'name' },
  { title: '类型', dataIndex: 'type', key: 'type', width: 120 },
  { title: '操作', key: 'action', width: 100 }
]

const relationColumns = [
  { title: '源节点', dataIndex: 'source', key: 'source' },
  { title: '关系', dataIndex: 'type', key: 'type', width: 150 },
  { title: '目标节点', dataIndex: 'target', key: 'target' },
  { title: '操作', key: 'action', width: 100 }
]

// 颜色映射
function getNodeTypeColor(type) {
  const colors = {
    'Drug': 'green',
    'Disease': 'red',
    'Gene': 'blue',
    'Protein': 'orange',
    'Symptom': 'purple'
  }
  return colors[type] || 'default'
}

function getRelationTypeColor(type) {
  const colors = {
    'TREATS': 'green',
    'CAUSES': 'red',
    'ASSOCIATED_WITH': 'orange',
    'TARGETS': 'cyan',
    'ENCODES': 'blue',
    'INTERACTS_WITH': 'purple'
  }
  return colors[type] || 'default'
}

// 获取数据
async function refreshData() {
  loading.value = true
  try {
    // 获取所有节点（这里需要后端提供相应的API）
    // 暂时使用多个类型的查询来获取节点
    const nodeTypes = ['Drug', 'Disease', 'Gene', 'Protein', 'Symptom']
    const nodesPromises = nodeTypes.map(type => 
      axios.get(`/api/entity/entities/${type}`).catch(() => ({ data: { entities: [] } }))
    )
    
    const nodesResponses = await Promise.all(nodesPromises)
    let allNodesList = []
    nodesResponses.forEach((response, index) => {
      if (response.data.success && response.data.entities) {
        const type = nodeTypes[index]
        allNodesList = allNodesList.concat(
          response.data.entities.map((entity, idx) => ({
            id: entity.id || `${type}_${idx}`,
            name: entity.name,
            type: type
          }))
        )
      }
    })
    
    allNodes.value = allNodesList
    
    // 获取关系（这里暂时使用空数组，需要后端提供关系统计API）
    allRelations.value = []
    
    message.success(`数据刷新成功：${allNodes.value.length}个节点`)
  } catch (error) {
    console.error('获取数据失败:', error)
    message.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 添加节点
async function handleAddNode() {
  addingNode.value = true
  try {
    const response = await axios.post('/api/knowledge/add/entity', {
      type: nodeForm.type,
      properties: {
        name: nodeForm.name,
        description: nodeForm.description
      }
    })

    if (response.data.success) {
      message.success('节点添加成功')
      // 重置表单
      nodeForm.name = ''
      nodeForm.type = ''
      nodeForm.description = ''
      // 刷新数据
      await refreshData()
    } else {
      message.error('节点添加失败')
    }
  } catch (error) {
    console.error('添加节点错误:', error)
    message.error(error.response?.data?.error || '节点添加失败')
  } finally {
    addingNode.value = false
  }
}

// 添加关系
async function handleAddRelation() {
  addingRelation.value = true
  try {
    // 首先需要通过名称查找节点ID
    const sourceNode = allNodes.value.find(n => n.name === relationForm.sourceName)
    const targetNode = allNodes.value.find(n => n.name === relationForm.targetName)
    
    if (!sourceNode || !targetNode) {
      message.error('源节点或目标节点不存在，请先添加节点')
      addingRelation.value = false
      return
    }
    
    const response = await axios.post('/api/knowledge/add/relation', {
      source_id: sourceNode.id,
      target_id: targetNode.id,
      type: relationForm.relationType,
      properties: {}
    })

    if (response.data.success) {
      message.success('关系添加成功')
      // 重置表单
      relationForm.sourceName = ''
      relationForm.relationType = ''
      relationForm.targetName = ''
      // 刷新数据
      await refreshData()
    } else {
      message.error('关系添加失败')
    }
  } catch (error) {
    console.error('添加关系错误:', error)
    message.error(error.response?.data?.error || '关系添加失败')
  } finally {
    addingRelation.value = false
  }
}

// 删除节点
async function removeNode(node) {
  try {
    await axios.delete(`/api/knowledge/delete/entity/${node.id}`)
    message.success('节点删除成功')
    await refreshData()
  } catch (error) {
    console.error('删除节点错误:', error)
    message.error('节点删除失败')
  }
}

// 删除关系
async function removeRelation(relation) {
  try {
    // 需要通过节点名称查找ID
    const sourceNode = allNodes.value.find(n => n.name === relation.source)
    const targetNode = allNodes.value.find(n => n.name === relation.target)
    
    if (!sourceNode || !targetNode) {
      message.error('无法找到相关节点')
      return
    }
    
    await axios.delete('/api/knowledge/delete/relation', {
      data: {
        source_id: sourceNode.id,
        target_id: targetNode.id,
        type: relation.type
      }
    })
    message.success('关系删除成功')
    await refreshData()
  } catch (error) {
    console.error('删除关系错误:', error)
    message.error('关系删除失败')
  }
}

// 搜索过滤
function filterNodes() {
  // computed属性会自动处理
}

function filterRelations() {
  // computed属性会自动处理
}

onMounted(() => {
  refreshData()
})
</script>

<style scoped>
.knowledge-management-container {
  min-height: calc(100vh - 64px);
  background: var(--bg-secondary);
}

.ant-page-header {
  border-bottom: 1px solid var(--border-color);
}

.ant-card {
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
}

.ant-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.ant-form-item {
  margin-bottom: 16px;
}
</style>
