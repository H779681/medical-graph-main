<template>
  <div class="drug-interaction-page">
    <div class="main-container">
      <div class="page-header">
        <h1 class="page-title">药物相互作用预测</h1>
      </div>

      <!-- 介绍文本区域 -->
      <div class="intro-section">
        <p class="intro-text">在这里，您可以输入药物对进行相互作用预测，查看药物相互作用的预测流程以及预测结果。</p>
      </div>

      <!-- 药物输入模块 -->
      <div class="input-container">
        <a-card class="section-card">
          <template #title>
            <span><SearchOutlined /> 药物对输入模块</span>
          </template>
          
          <!-- 智能搜索栏 -->
          <a-card class="mb-4" title="智能搜索栏">
            <a-row :gutter="16">
              <a-col :span="12">
                <a-form-item label="药物 1">
                  <a-input-group compact>
                    <a-input 
                      v-model:value="drug1Input" 
                      placeholder="输入药物名称或 ID..." 
                      style="width: calc(100% - 40px)"
                    />
                    <a-button type="primary" @click="searchDrug('drug1')" style="width: 40px">
                      <SearchOutlined />
                    </a-button>
                  </a-input-group>
                  <div class="search-tip" v-if="!drug1Info.show">
                    提示：输入药物名称，例如"华法林"，点击搜索按钮，即可查看药物相关信息。
                  </div>
                  <div class="search-result" v-if="drug1Info.show">
                    <h6>{{ drug1Info.name }} ({{ drug1Info.englishName }})</h6>
                    <p><small>分子式: {{ drug1Info.formula }} | ID: {{ drug1Info.id }}</small></p>
                    <p><small>靶点蛋白: {{ drug1Info.targetProteins.join(', ') }}</small></p>
                  </div>
                </a-form-item>
              </a-col>
              <a-col :span="12">
                <a-form-item label="药物 2">
                  <a-input-group compact>
                    <a-input 
                      v-model:value="drug2Input" 
                      placeholder="输入药物名称或 ID..." 
                      style="width: calc(100% - 40px)"
                    />
                    <a-button type="primary" @click="searchDrug('drug2')" style="width: 40px">
                      <SearchOutlined />
                    </a-button>
                  </a-input-group>
                  <div class="search-tip" v-if="!drug2Info.show">
                    提示：输入药物名称，例如：输入 "阿司匹林"，点击搜索按钮，即可查看药物相关信息。
                  </div>
                  <div class="search-result" v-if="drug2Info.show">
                    <h6>{{ drug2Info.name }} ({{ drug2Info.englishName }})</h6>
                    <p><small>分子式: {{ drug2Info.formula }} | ID: {{ drug2Info.id }}</small></p>
                    <p><small>靶点蛋白: {{ drug2Info.targetProteins.join(', ') }}</small></p>
                  </div>
                </a-form-item>
              </a-col>
            </a-row>
          </a-card>

          <!-- 特征可视化面板 -->
          <a-card title="特征可视化面板">
            <a-tabs v-model:activeKey="activeTab">
              <a-tab-pane key="protein" tab="蛋白质序列">
                <a-row :gutter="24">
                  <a-col :span="12">
                    <div class="protein-title-container">
                      <h5 class="protein-title">VKORC1 蛋白质序列 (华法林靶点)</h5>
                    </div>
                    <div class="protein-sequence-container">
                      <div class="protein-sequence">
                        <pre>MWSRRRSGHL<span class="highlight">WAACLVLLSA</span>WHTLRFNSQY
LCKVAQLTSF<span class="highlight">EEMKKGHIYQ</span>EELIKGCTEF
VGQEPKSLVH<span class="highlight">TVAALAASLA</span>ASVQVLDTCS
QEEPQTSRED</pre>
                      </div>
                      <a-alert 
                        message="ESM2 - 8M 编码中... 高亮区域表示关键结合位点" 
                        type="info" 
                        show-icon 
                        class="protein-alert"
                      />
                    </div>
                  </a-col>
                  <a-col :span="12">
                    <div class="protein-title-container">
                      <h5 class="protein-title">PTGS1 蛋白质序列 (阿司匹林靶点)</h5>
                    </div>
                    <div class="protein-sequence-container">
                      <div class="protein-sequence">
                        <pre>MSRQSISLRF<span class="highlight">PLLLLLLSPI</span>LPAVFPGVAS
ANPCCSHPCQ<span class="highlight">NRGVCMSVGF</span>DQYKCDCTRT
GFYGENCTTPEFLTRIKLLL<span class="highlight">KPTPNTVHYT</span>
LRSDRVTLGG</pre>
                      </div>
                      <a-alert 
                        message="ESM2 - 8M 编码中... 高亮区域表示关键结合位点" 
                        type="info" 
                        show-icon 
                        class="protein-alert"
                      />
                    </div>
                  </a-col>
                </a-row>
              </a-tab-pane>

              <a-tab-pane key="molecule" tab="分子结构">
                <a-row :gutter="16">
                  <a-col :span="12">
                    <h6>华法林分子结构</h6>
                    <div class="molecule-3d">
                      <img src="/drug-interaction/Warfarin_Conformer3D_medium.webp" class="img-fluid" alt="华法林分子结构">
                    </div>
                  </a-col>
                  <a-col :span="12">
                    <h6>阿司匹林分子结构</h6>
                    <div class="molecule-3d">
                      <img src="/drug-interaction/Aspirin_Conformer3D_medium.webp" class="img-fluid" alt="阿司匹林分子结构">
                    </div>
                  </a-col>
                </a-row>
              </a-tab-pane>

              <a-tab-pane key="knowledge">
                <template #tab>
                  <span><ApartmentOutlined /> 知识图谱</span>
                </template>
                <div class="knowledge-graph-container">
                  <div class="graph-toolbar">
                    <a-space>
                      <a-tag color="success">
                        <CheckCircleOutlined /> 图谱已加载
                      </a-tag>
                      <a-tag>
                        <InfoCircleOutlined /> 支持拖拽、缩放、悬停查看详情
                      </a-tag>
                    </a-space>
                  </div>
                  <div class="knowledge-graph-wrapper">
                    <div v-if="graphLoading" class="graph-loading">
                      <a-spin size="large" tip="知识图谱加载中..." />
                    </div>
                    <iframe 
                      id="myiframe" 
                      src="/drug-interaction/知识图谱.html" 
                      class="knowledge-graph-iframe"
                      @load="onGraphLoaded"
                    ></iframe>
                  </div>
                  <div class="graph-footer">
                    <div class="footer-text">药物关联知识图谱</div>
                    <div class="footer-desc">包含13种实体类型: 药物、蛋白质、疾病、副作用、通路...</div>
                  </div>
                </div>
              </a-tab-pane>
            </a-tabs>
          </a-card>
        </a-card>
      </div>

      <!-- 预测流程模块 -->
      <div class="prediction-container">
        <a-card class="section-card">
          <template #title>
            <span><SettingOutlined /> 预测流程演示</span>
          </template>
          
          <a-row :gutter="16">
            <!-- 特征融合动画 -->
            <a-col :span="16">
              <a-card title="特征融合动画">
                <div class="feature-fusion">
                  <img src="/drug-interaction/特征融合流程动画.webp" class="img-fluid" alt="特征融合流程">
                </div>
                <a-row :gutter="16" class="mt-3" style="display: flex; align-items: stretch;">
                  <a-col :span="8">
                    <a-card size="small" style="height: 100%;">
                      <h6 class="card-title">底层</h6>
                      <p class="card-text">三种特征独立处理</p>
                    </a-card>
                  </a-col>
                  <a-col :span="8">
                    <a-card size="small" style="height: 100%;">
                      <h6 class="card-title">中层</h6>
                      <p class="card-text">AF层多头注意力流动</p>
                    </a-card>
                  </a-col>
                  <a-col :span="8">
                    <a-card size="small" style="height: 100%;">
                      <h6 class="card-title">顶层</h6>
                      <p class="card-text">TPF层特征乘积运算</p>
                    </a-card>
                  </a-col>
                </a-row>
              </a-card>
            </a-col>

            <!-- 关键参数动态调节 -->
            <a-col :span="8">
              <a-card title="关键参数动态调节">
                <div class="slider-container">
                  <label class="form-label">注意力头数 (h)</label>
                  <a-slider v-model:value="attentionHeads" :min="2" :max="5" :step="1" />
                  <div class="d-flex justify-content-between">
                    <span>2</span>
                    <span>3</span>
                    <span>4</span>
                    <span>5</span>
                  </div>
                  <div class="text-center mt-2">
                    <a-tag color="success">当前值: {{ attentionHeads }}</a-tag>
                  </div>
                </div>
                <div class="slider-container">
                  <label class="form-label">学习率</label>
                  <a-slider v-model:value="learningRate" :min="1" :max="5" :step="1" />
                  <div class="d-flex justify-content-between">
                    <span>0.0001</span>
                    <span>0.001</span>
                    <span>0.01</span>
                    <span>0.1</span>
                    <span>1.0</span>
                  </div>
                  <div class="text-center mt-2">
                    <a-tag color="success">当前值: {{ learningRateValue }}</a-tag>
                  </div>
                </div>
                <a-alert class="mt-3" message="调整参数可实时观察模型性能变化" type="info" show-icon />
              </a-card>
            </a-col>

            <!-- 中间结果监控 -->
            <a-col :span="24" class="mt-4">
              <a-card title="中间结果监控">
                <a-row :gutter="16">
                  <a-col :span="8" class="text-center">
                    <h6>特征向量可视化 (t-SNE)</h6>
                    <div class="visualization-container">
                      <img src="/drug-interaction/t-SNE.webp" alt="t-SNE" style="width: 300px; height: 300px; cursor: pointer;" @click="window.open('/drug-interaction/t-SNE.webp')">
                    </div>
                  </a-col>
                  <a-col :span="8" class="text-center">
                    <h6>模态贡献度热力图</h6>
                    <div class="visualization-container">
                      <img src="/drug-interaction/药物相互作用.webp" alt="模态贡献度" style="width: 280px; height: 280px; cursor: pointer;" @click="window.open('/drug-interaction/药物相互作用.webp')">
                    </div>
                  </a-col>
                  <a-col :span="8" class="text-center">
                    <h6>损失函数变化曲线</h6>
                    <div class="visualization-container">
                      <img src="/drug-interaction/color.webp" style="width: 280px; height: 50px;">
                      <img src="/drug-interaction/训练损失曲线.webp" alt="训练损失曲线" style="width: 300px; height: 198px; cursor: pointer;" @click="window.open('/drug-interaction/训练损失曲线.webp')">
                    </div>
                  </a-col>
                </a-row>
              </a-card>
            </a-col>
          </a-row>
        </a-card>
      </div>

      <!-- 结果展示模块 -->
      <div class="results-container">
        <a-card class="section-card">
          <template #title>
            <span><BarChartOutlined /> 结果展示系统</span>
          </template>
          
          <a-row :gutter="16">
            <!-- 风险等级矩阵 -->
            <a-col :span="14">
              <a-card title="风险等级矩阵">
                <div class="risk-matrix">
                  <div class="text-center py-3">
                    <h6>华法林 - 阿司匹林相互作用风险预测</h6>
                  </div>
                  <a-table 
                    :dataSource="riskData" 
                    :columns="riskColumns" 
                    :pagination="false"
                    size="small"
                    bordered
                  >
                    <template #bodyCell="{ column, record }">
                      <template v-if="column.key === 'riskLevel'">
                        <a-tag :color="getRiskColor(record.riskLevel)">
                          {{ record.riskLevel }}
                        </a-tag>
                      </template>
                    </template>
                  </a-table>
                  <a-alert 
                    class="mt-3" 
                    message="警告: 华法林与阿司匹林联用显著增加出血风险，建议医生密切监测INR值" 
                    type="error" 
                    show-icon 
                  />
                </div>
              </a-card>
            </a-col>

            <!-- 性能指标 -->
            <a-col :span="10">
              <a-card title="性能指标">
                <div class="performance-container">
                  <a-table 
                    :dataSource="performanceData" 
                    :columns="performanceColumns" 
                    :pagination="false"
                    bordered
                    size="small"
                  />
                  <div class="visualization-container">
                    <div class="text-center">
                      <h6 style="margin-bottom: 12px;">ROC曲线 (AUC = 0.94)</h6>
                      <img src="/drug-interaction/ROC.webp" alt="ROC曲线" style="max-width: 100%; height: auto; cursor: pointer;" @click="window.open('/drug-interaction/ROC.webp')">
                    </div>
                  </div>
                </div>
              </a-card>
            </a-col>
          </a-row>
        </a-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { SearchOutlined, SettingOutlined, BarChartOutlined, ApartmentOutlined, CheckCircleOutlined, InfoCircleOutlined } from '@ant-design/icons-vue'
import { message } from 'ant-design-vue'

// 药物搜索相关
const drug1Input = ref('')
const drug2Input = ref('')
const drug1Info = ref({ show: false, name: '', englishName: '', formula: '', id: '', targetProteins: [] })
const drug2Info = ref({ show: false, name: '', englishName: '', formula: '', id: '', targetProteins: [] })

// 预设药物数据库（支持中文名、英文名、DrugBank ID搜索）
const drugDatabase = {
  // 华法林
  '华法林': {
    name: '华法林',
    englishName: 'Warfarin',
    formula: 'C₁₉H₁₆O₄',
    id: 'DB00682',
    targetProteins: ['VKORC1', 'CYP2C9']
  },
  'warfarin': {
    name: '华法林',
    englishName: 'Warfarin',
    formula: 'C₁₉H₁O₄',
    id: 'DB00682',
    targetProteins: ['VKORC1', 'CYP2C9']
  },
  'db00682': {
    name: '华法林',
    englishName: 'Warfarin',
    formula: 'C₁₉H₁₆O₄',
    id: 'DB00682',
    targetProteins: ['VKORC1', 'CYP2C9']
  },
  // 阿司匹林
  '阿司匹林': {
    name: '阿司匹林',
    englishName: 'Aspirin',
    formula: 'C₉H₈O₄',
    id: 'DB00945',
    targetProteins: ['PTGS1', 'PTGS2']
  },
  'aspirin': {
    name: '阿司匹林',
    englishName: 'Aspirin',
    formula: 'C₉H₈O₄',
    id: 'DB00945',
    targetProteins: ['PTGS1', 'PTGS2']
  },
  'db00945': {
    name: '阿司匹林',
    englishName: 'Aspirin',
    formula: 'C₉H₈O₄',
    id: 'DB00945',
    targetProteins: ['PTGS1', 'PTGS2']
  },
  // 可以添加更多药物...
  '布洛芬': {
    name: '布洛芬',
    englishName: 'Ibuprofen',
    formula: 'C₁₃H₁₈O₂',
    id: 'DB01050',
    targetProteins: ['PTGS1', 'PTGS2']
  },
  'ibuprofen': {
    name: '布洛芬',
    englishName: 'Ibuprofen',
    formula: 'C₁₃H₁₈O₂',
    id: 'DB01050',
    targetProteins: ['PTGS1', 'PTGS2']
  },
  'db01050': {
    name: '布洛芬',
    englishName: 'Ibuprofen',
    formula: 'C₁₃H₁₈O₂',
    id: 'DB01050',
    targetProteins: ['PTGS1', 'PTGS2']
  }
}

// 知识图谱加载状态
const graphLoading = ref(true)

// Tab切换
const activeTab = ref('protein')

// 滑块参数
const attentionHeads = ref(3)
const learningRate = ref(3)

const learningRateValue = computed(() => {
  const values = ['0.0001', '0.001', '0.01', '0.1', '1.0']
  return values[learningRate.value - 1] || '0.01'
})

// 风险数据
const riskData = ref([
  { key: '1', type: '出血风险增加', probability: 0.89, riskLevel: '高风险' },
  { key: '2', type: '抗凝作用增强', probability: 0.76, riskLevel: '中高风险' },
  { key: '3', type: '胃肠道刺激', probability: 0.65, riskLevel: '中高风险' },
  { key: '4', type: '肝酶水平变化', probability: 0.42, riskLevel: '中等风险' },
  { key: '5', type: '肾功能影响', probability: 0.28, riskLevel: '低风险' }
])

const riskColumns = [
  { title: '相互作用类型', dataIndex: 'type', key: 'type' },
  { title: '风险概率', dataIndex: 'probability', key: 'probability' },
  { title: '风险等级', dataIndex: 'riskLevel', key: 'riskLevel' }
]

// 性能数据
const performanceData = ref([
  { key: '1', metric: '准确率 (Accuracy)', value: 0.92 },
  { key: '2', metric: '精确率 (Precision)', value: 0.89 },
  { key: '3', metric: '召回率 (Recall)', value: 0.87 },
  { key: '4', metric: 'F1分数', value: 0.88 },
  { key: '5', metric: 'AUC', value: 0.94 }
])

const performanceColumns = [
  { title: '指标', dataIndex: 'metric', key: 'metric' },
  { title: '值', dataIndex: 'value', key: 'value' }
]

// 搜索药物方法
const searchDrug = (drugType) => {
  // 获取输入值
  const inputValue = drugType === 'drug1' ? drug1Input.value : drug2Input.value
  
  // 输入验证
  if (!inputValue || inputValue.trim() === '') {
    message.warning('请输入药物名称或ID')
    return
  }
  
  // 标准化输入（转小写、去空格）
  const normalizedInput = inputValue.trim().toLowerCase()
  
  // 在数据库中查找药物
  const drugData = drugDatabase[normalizedInput]
  
  if (drugData) {
    // 找到药物，更新显示信息
    if (drugType === 'drug1') {
      drug1Info.value = {
        show: true,
        ...drugData
      }
    } else {
      drug2Info.value = {
        show: true,
        ...drugData
      }
    }
    message.success(`已找到药物: ${drugData.name}`)
  } else {
    // 未找到药物
    if (drugType === 'drug1') {
      drug1Info.value.show = false
    } else {
      drug2Info.value.show = false
    }
    message.error(`未找到药物: ${inputValue}，请检查输入或使用示例药物（华法林、阿司匹林、布洛芬）`)
  }
}

// 获取风险颜色
const getRiskColor = (level) => {
  const colorMap = {
    '高风险': 'red',
    '中高风险': 'orange',
    '中等风险': 'blue',
    '低风险': 'green'
  }
  return colorMap[level] || 'default'
}

// 图谱加载完成事件
const onGraphLoaded = () => {
  graphLoading.value = false
  console.log('知识图谱加载完成')
  message.success('知识图谱加载成功')
}
</script>

<style scoped>
/* 引入优雅的中文字体 */
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

.drug-interaction-page {
  min-height: 100vh;
  background: #FEF9E6;
  color: #213547;
  padding: 40px 20px;
  font-family: 'Inter', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: optimizeLegibility;
}

.main-container {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 10px;
}

.page-title {
  font-size: 3.2rem;
  font-weight: 700;
  color: #597737;
  letter-spacing: 3px;
  line-height: 1.2;
  margin: 0;
  background: linear-gradient(135deg, #597737 0%, #8BAA6B 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 2px 4px rgba(89, 119, 55, 0.1);
}

.intro-section {
  margin-bottom: 40px;
  padding: 0 10px;
}

.intro-text {
  font-size: 1.1rem;
  line-height: 2;
  color: #4a5568;
  text-align: center;
  max-width: 980px;
  margin: 0 auto;
  font-weight: 400;
  letter-spacing: 0.5px;
}

.section-card {
  margin-top: 30px;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.08);
  border-radius: 24px;
}

/* 卡片标题样式优化 */
:deep(.ant-card-head) {
  border-bottom: 2px solid #e8e8e8;
  padding: 0 24px;
  min-height: 64px;
}

:deep(.ant-card-head-title) {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  letter-spacing: 0.5px;
  padding: 16px 0;
}

:deep(.ant-tabs-tab) {
  font-size: 1rem;
  font-weight: 500;
  color: #4a5568;
  transition: all 0.3s ease;
}

:deep(.ant-tabs-tab-active .ant-tabs-tab-btn) {
  color: #597737;
  font-weight: 600;
}

.search-tip {
  margin-top: 12px;
  color: #718096;
  line-height: 1.8;
  font-size: 0.95rem;
  font-weight: 400;
}

.search-result {
  border-left: 3px solid #8BAA6B;
  padding-left: 12px;
  margin-top: 14px;
  background: linear-gradient(to right, #f8f9fa, #ffffff);
  padding: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.search-result h6 {
  font-size: 1.2rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 10px 0;
  letter-spacing: 0.3px;
}

.search-result p {
  font-size: 0.95rem;
  color: #4a5568;
  margin: 8px 0;
  line-height: 1.7;
  font-weight: 400;
}

.search-result small {
  font-size: 0.9rem;
  color: #718096;
}

.molecule-3d {
  min-height: 250px;
  background: #ffffff;
  padding: 18px;
  border-radius: 18px;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.04);
}

/* 知识图谱样式优化 */
.knowledge-graph-container {
  height: 550px;
  display: flex;
  flex-direction: column;
  border: 2px solid #e8e8e8;
  border-radius: 12px;
  overflow: hidden;
  background: #fafafa;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  position: relative;
}

.graph-toolbar {
  padding: 12px 16px;
  background: #ffffff;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  z-index: 2;
}

:deep(.ant-tag) {
  font-size: 0.85rem;
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 6px;
}

.knowledge-graph-wrapper {
  flex: 1;
  position: relative;
  background: #ffffff;
  overflow: hidden;
}

.knowledge-graph-iframe {
  width: 100%;
  height: 100%;
  border: none;
  background: #ffffff;
  transition: opacity 0.3s ease;
}

.graph-footer {
  padding: 12px 16px;
  background: rgba(89, 119, 55, 0.95);
  color: white;
  text-align: center;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  z-index: 2;
  backdrop-filter: blur(10px);
}

.footer-text {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 4px;
  letter-spacing: 0.5px;
}

.footer-desc {
  font-size: 0.85rem;
  opacity: 0.95;
  font-weight: 400;
}

.feature-fusion {
  min-height: 300px;
  background: #ffffff;
  padding: 18px;
  border-radius: 18px;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.04);
}

.visualization-container {
  min-height: 280px;
  background: #ffffff;
  padding: 18px;
  border-radius: 18px;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.04);
}

.risk-matrix {
  min-height: 360px;
}

.performance-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.performance-container .visualization-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 380px;
  background: #ffffff;
  padding: 18px;
  border-radius: 18px;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.04);
}

.slider-container {
  padding: 18px;
  background: var(--surface);
  border: 1px solid rgba(89, 119, 55, 0.12);
  border-radius: 18px;
  margin-bottom: 16px;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  font-size: 0.95rem;
  color: #4a5568;
  letter-spacing: 0.3px;
}

.img-fluid {
  max-width: 100%;
  height: auto;
  border-radius: 18px;
}

.text-center {
  text-align: center;
}

.mt-2 {
  margin-top: 0.5rem;
}

.mt-3 {
  margin-top: 1rem;
}

.mt-4 {
  margin-top: 1.5rem;
}

.mb-4 {
  margin-bottom: 1.5rem;
}

.py-3 {
  padding-top: 1rem;
  padding-bottom: 1rem;
}

.d-flex {
  display: flex;
}

.justify-content-between {
  justify-content: space-between;
}

/* 表格字体优化 */
:deep(.ant-table) {
  font-size: 0.95rem;
  font-family: inherit;
}

:deep(.ant-table-thead > tr > th) {
  font-weight: 600;
  color: #2d3748;
  font-size: 0.95rem;
  letter-spacing: 0.3px;
}

:deep(.ant-table-tbody > tr > td) {
  color: #4a5568;
  font-size: 0.95rem;
}

/* Alert 组件字体优化 */
:deep(.ant-alert-message) {
  font-size: 0.95rem;
  font-weight: 500;
}

/* Tag 组件字体优化 */
:deep(.ant-tag) {
  font-size: 0.85rem;
  font-weight: 500;
}

/* 中间结果监控标题优化 */
.visualization-container h6 {
  font-size: 1.35rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 16px;
  letter-spacing: 0.5px;
  line-height: 1.4;
  position: relative;
  padding-bottom: 12px;
}

.visualization-container h6::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 60px;
  height: 3px;
  background: linear-gradient(90deg, #597737, #8BAA6B);
  border-radius: 2px;
}

/* 特征融合动画卡片标题 */
.card-title {
  font-size: 1.1rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 8px;
  letter-spacing: 0.3px;
}

.card-text {
  font-size: 0.9rem;
  color: #718096;
  margin: 0;
  line-height: 1.6;
  font-weight: 400;
}

.highlight {
  background: rgba(138, 177, 113, 0.2);
  border-radius: 2px;
  padding: 1px 3px;
  font-weight: 500;
  color: #2d3748;
  transition: all 0.2s ease;
}

.highlight:hover {
  background: rgba(138, 177, 113, 0.3);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-title {
    font-size: 2.2rem;
    letter-spacing: 2px;
  }
  
  .intro-text {
    font-size: 1rem;
    line-height: 1.8;
  }
  
  .section-card {
    padding: 16px;
  }
  
  :deep(.ant-card-head-title) {
    font-size: 1.1rem;
  }
  
  .visualization-container h6 {
    font-size: 0.95rem;
    letter-spacing: 0.3px;
  }
  
  .visualization-container h6::after {
    width: 40px;
    height: 2px;
  }
}
</style>