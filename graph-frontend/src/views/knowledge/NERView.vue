<template>
  <div class="knowledge-management-container">
    <a-page-header
      title="实体识别"
      sub-title="从医疗文本中自动识别医药实体（疾病、药物、症状等）"
      :style="{ background: 'var(--bg-primary)', padding: '24px' }"
    >
      <template #extra>
        <a-button type="primary" @click="handleConvert">
          <template #icon><SearchOutlined /></template>
          开始识别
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
            placeholder="请输入医疗相关文本，例如：&#10;患者患有糖尿病和高血压，正在服用阿司匹林和对乙酰氨基酚。&#10;&#10;系统将自动识别其中的疾病、药物等实体..." 
            :rows="12" 
            :style="{ fontSize: '14px', lineHeight: '1.8' }"
          />
        </a-card>
      </a-col>

      <!-- 识别结果区域 -->
      <a-col :xs="24" :lg="12">
        <a-card title="识别出的医药实体" :bordered="false">
          <a-empty v-if="entities.length === 0" description="暂无识别结果，请在左侧输入文本后点击'开始识别'" />
          
          <div v-else>
            <a-statistic 
              title="识别实体数量" 
              :value="entities.length" 
              :value-style="{ color: '#3f8600' }"
              :style="{ marginBottom: '16px' }"
            />
            
            <a-list 
              item-layout="horizontal" 
              :data-source="entities"
              :pagination="{ pageSize: 10, size: 'small' }"
            >
              <template #renderItem="{ item }">
                <a-list-item>
                  <a-tag :color="getEntityTypeColor(item.type)" style="margin-right: 8px; font-size: 12px;">
                    {{ item.type }}
                  </a-tag>
                  <span style="font-weight: 500;">{{ item.text }}</span>
                </a-list-item>
              </template>
            </a-list>
          </div>
        </a-card>
      </a-col>
    </a-row>

    <!-- 实体类型说明 -->
    <a-card title="支持的实体类型" :bordered="false" style="margin: 0 24px 24px;">
      <a-row :gutter="[16, 16]">
        <a-col :xs="12" :sm="8" :md="6" v-for="type in entityTypes" :key="type.name">
          <a-tag :color="type.color" style="font-size: 13px; padding: 6px 12px;">
            {{ type.name }}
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
const entities = ref([])

// 实体类型配置
const entityTypes = [
  { name: '疾病', color: 'red' },
  { name: '症状', color: 'orange' },
  { name: '药物', color: 'green' },
  { name: '解剖部位', color: 'blue' },
  { name: '检查', color: 'purple' },
  { name: '治疗', color: 'cyan' },
  { name: '实验室检验', color: 'magenta' },
  { name: '设备', color: 'gold' },
  { name: '微生物类', color: 'lime' }
]

// 获取实体类型对应的颜色
function getEntityTypeColor(type) {
  const typeConfig = entityTypes.find(t => t.name === type)
  return typeConfig ? typeConfig.color : 'default'
}

// 调用后端API进行实体识别
async function handleConvert() {
  if (!inputText.value.trim()) {
    message.warning('请输入文本内容')
    entities.value = []
    return
  }

  try {
    message.loading({ content: '正在识别实体...', key: 'recognize' })
    
    const response = await axios.post('/api/entity/recognize', {
      text: inputText.value
    })

    if (response.data.success) {
      // 转换后端返回的数据格式
      entities.value = response.data.entities.map(entity => ({
        text: entity.name,
        type: entity.type
      }))
      
      message.success({ 
        content: `成功识别 ${entities.value.length} 个实体`, 
        key: 'recognize' 
      })
    } else {
      message.error({ content: '识别失败', key: 'recognize' })
    }
  } catch (error) {
    console.error('实体识别错误:', error)
    message.error({ 
      content: error.response?.data?.error || '识别失败，请检查后端服务是否运行', 
      key: 'recognize' 
    })
    entities.value = []
  }
}

// 文件上传处理函数
function handleFileUpload(file) {
  const reader = new FileReader()
  reader.onload = function(e) {
    inputText.value = e.target.result
    message.info('文件上传成功，请点击"开始识别"')
  }
  reader.onerror = function() {
    message.error('文件读取失败')
  }
  reader.readAsText(file)
  return false // 不自动上传文件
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
</style>
