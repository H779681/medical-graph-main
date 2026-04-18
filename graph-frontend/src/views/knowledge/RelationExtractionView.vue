<template>
  <div class="knowledge-management-container">
    <a-page-header
      title="关系抽取"
      sub-title="从医疗文本中自动抽取出实体间的关系（药物治疗疾病、疾病相关基因等）"
      :style="{ background: 'var(--bg-primary)', padding: '24px' }"
    >
      <template #extra>
        <a-button type="primary" @click="handleExtract">
          <template #icon><SearchOutlined /></template>
          开始抽取
        </a-button>
      </template>
    </a-page-header>

    <a-row :gutter="[24, 24]" style="padding: 0 24px 24px;">
      <!-- 输入区域 -->
      <a-col :xs="24" :lg="12">
        <a-card title="请输入医疗文本或上传文件" :bordered="false">
          <a-upload 
            :file-list="[]" 
            :before-upload="handleFileUpload" 
            accept=".txt"
            :show-upload-list="false"
          >
            <a-button>
              <template #icon><UploadOutlined /></template>
              点击上传文本文件
            </a-button>
          </a-upload>
          <a-divider />
          <a-textarea 
            v-model:value="inputText" 
            placeholder="请输入包含实体关系的医疗文本，例如：&#10;阿司匹林可以治疗头痛和高血压。EGFR基因编码表皮生长因子受体蛋白。&#10;&#10;系统将自动抽取其中的实体关系..." 
            :rows="12" 
            :style="{ fontSize: '14px', lineHeight: '1.8' }"
          />
        </a-card>
      </a-col>

      <!-- 抽取结果区域 -->
      <a-col :xs="24" :lg="12">
        <a-card title="抽取出的实体关系" :bordered="false">
          <a-empty v-if="relations.length === 0" description="暂无抽取结果，请在左侧输入文本后点击'开始抽取'" />
          
          <div v-else>
            <a-statistic 
              title="抽取关系数量" 
              :value="relations.length" 
              :value-style="{ color: '#1890ff' }"
              :style="{ marginBottom: '16px' }"
            />
            
            <a-list 
              item-layout="vertical" 
              :data-source="relations"
              :pagination="{ pageSize: 5, size: 'small' }"
            >
              <template #renderItem="{ item }">
                <a-list-item>
                  <a-card size="small" :bordered="true" style="width: 100%;">
                    <template #title>
                      <a-tag :color="getRelationColor(item.type)" style="margin-right: 8px;">
                        {{ item.type }}
                      </a-tag>
                      <span style="font-size: 14px; font-weight: 500;">{{ item.type }}</span>
                    </template>
                    
                    <a-descriptions size="small" :column="1" :bordered="false">
                      <a-descriptions-item label="源实体">
                        <a-tag :color="getEntityTypeColor(item.source.type)" size="small">
                          {{ item.source.type }}
                        </a-tag>
                        <strong>{{ item.source.name }}</strong>
                      </a-descriptions-item>
                      
                      <a-descriptions-item label="目标实体">
                        <a-tag :color="getEntityTypeColor(item.target.type)" size="small">
                          {{ item.target.type }}
                        </a-tag>
                        <strong>{{ item.target.name }}</strong>
                      </a-descriptions-item>
                    </a-descriptions>
                  </a-card>
                </a-list-item>
              </template>
            </a-list>
          </div>
        </a-card>
      </a-col>
    </a-row>

    <!-- 关系类型说明 -->
    <a-card title="支持的关系类型" :bordered="false" style="margin: 0 24px 24px;">
      <a-row :gutter="[16, 16]">
        <a-col :xs="12" :sm="8" :md="6" v-for="rel in relationTypes" :key="rel.name">
          <a-tag :color="rel.color" style="font-size: 13px; padding: 6px 12px;">
            {{ rel.name }}
          </a-tag>
        </a-col>
      </a-row>
    </a-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { SearchOutlined, UploadOutlined } from '@ant-design/icons-vue'
import axios from 'axios'

const inputText = ref('')
const relations = ref([])

// 关系类型配置
const relationTypes = [
  { name: 'TREATS', color: 'green', desc: '药物治疗' },
  { name: 'CAUSES', color: 'red', desc: '导致/引起' },
  { name: 'ASSOCIATED_WITH', color: 'orange', desc: '相关联' },
  { name: 'ENCODES', color: 'blue', desc: '编码' },
  { name: 'TARGETS', color: 'cyan', desc: '靶向' },
  { name: 'INTERACTS_WITH', color: 'purple', desc: '相互作用' }
]

// 实体类型颜色映射
const entityTypeColors = {
  '疾病': 'red',
  '药物': 'green',
  '基因': 'blue',
  '蛋白质': 'orange',
  '症状': 'orange',
  '检查': 'purple'
}

function getRelationColor(type) {
  const relConfig = relationTypes.find(r => r.name === type.toUpperCase())
  return relConfig ? relConfig.color : 'default'
}

function getEntityTypeColor(type) {
  return entityTypeColors[type] || 'default'
}

// 调用后端API进行关系抽取
async function handleExtract() {
  if (!inputText.value.trim()) {
    message.warning('请输入文本内容')
    relations.value = []
    return
  }

  try {
    message.loading({ content: '正在抽取关系...', key: 'extract' })
    
    const response = await axios.post('/api/relation/extract', {
      text: inputText.value
    })

    if (response.data.success) {
      relations.value = response.data.relations
      
      message.success({ 
        content: `成功抽取 ${relations.value.length} 个关系`, 
        key: 'extract' 
      })
    } else {
      message.error({ content: '抽取失败', key: 'extract' })
    }
  } catch (error) {
    console.error('关系抽取错误:', error)
    message.error({ 
      content: error.response?.data?.error || '抽取失败，请检查后端服务是否运行', 
      key: 'extract' 
    })
    relations.value = []
  }
}

// 文件上传处理函数
function handleFileUpload(file) {
  const reader = new FileReader()
  reader.onload = function(e) {
    inputText.value = e.target.result
    message.info('文件上传成功，请点击"开始抽取"')
  }
  reader.onerror = function() {
    message.error('文件读取失败')
  }
  reader.readAsText(file)
  return false
}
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

.ant-list-item {
  padding: 12px 0;
  border-bottom: 1px solid var(--border-color);
}

.ant-list-item:last-child {
  border-bottom: none;
}

.ant-descriptions-item-label {
  font-weight: 500;
  color: var(--text-secondary);
}
</style>
