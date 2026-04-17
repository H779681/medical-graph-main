<template>
  <div class="contact-page">
    <div class="main-container">
      <!-- 页面标题区域 -->
      <div class="page-header">
        <h1 class="page-title">联系我们</h1>
        <p class="page-subtitle">我们随时为您提供帮助，选择您偏好的方式与我们取得联系</p>
      </div>

      <!-- 快速联系方式 -->
      <div class="quick-contact-section">
        <a-row :gutter="[24, 24]">
          <a-col :xs="24" :sm="12" :lg="8" v-for="(item, index) in quickContacts" :key="index">
            <a-card 
              class="quick-contact-card" 
              :class="{ 'hover-active': hoveredIndex === index }"
              @mouseenter="handleCardHover(index)"
              @mouseleave="handleCardHover(null)"
              hoverable
            >
              <div class="card-icon-wrapper">
                <component :is="item.icon" class="card-icon" />
              </div>
              <h3 class="card-title">{{ item.title }}</h3>
              <p class="card-content">
                <template v-if="item.type === 'email'">
                  <a :href="item.link" class="contact-link">{{ item.contact }}</a>
                  <span class="contact-hint">发送邮件给我们</span>
                </template>
                <template v-else-if="item.type === 'qq'">
                  <span class="contact-value">{{ item.contact }}</span>
                  <span class="contact-hint">QQ在线咨询</span>
                </template>
                <template v-else-if="item.type === 'phone'">
                  <span class="contact-value">{{ item.contact }}</span>
                  <span class="contact-hint">工作时间：周一至周五 9:00-18:00</span>
                </template>
              </p>
            </a-card>
          </a-col>
        </a-row>
      </div>

      <!-- 主要内容区域：表单 + 常见问题 -->
      <a-row :gutter="[32, 32]" class="main-content">
        <!-- 在线留言表单 -->
        <a-col :xs="24" :lg="14">
          <a-card class="form-card" :bordered="false">
            <template #title>
              <div class="card-title-header">
                <MessageOutlined class="title-icon" />
                <span>在线留言</span>
              </div>
            </template>
            <a-form
              :model="formState"
              name="contactForm"
              @finish="onFinish"
              @finishFailed="onFinishFailed"
              layout="vertical"
              class="contact-form"
            >
              <a-row :gutter="24">
                <a-col :xs="24" :sm="12">
                  <a-form-item
                    label="姓名"
                    name="name"
                    :rules="[{ required: true, message: '请输入您的姓名!' }]"
                  >
                    <a-input v-model:value="formState.name" placeholder="请输入您的姓名" size="large">
                      <template #prefix>
                        <UserOutlined />
                      </template>
                    </a-input>
                  </a-form-item>
                </a-col>
                <a-col :xs="24" :sm="12">
                  <a-form-item
                    label="邮箱"
                    name="email"
                    :rules="[
                      { required: true, message: '请输入您的邮箱!' },
                      { type: 'email', message: '请输入有效的邮箱地址!' }
                    ]"
                  >
                    <a-input v-model:value="formState.email" placeholder="请输入您的邮箱" size="large">
                      <template #prefix>
                        <MailOutlined />
                      </template>
                    </a-input>
                  </a-form-item>
                </a-col>
              </a-row>

              <a-form-item
                label="主题"
                name="subject"
                :rules="[{ required: true, message: '请输入消息主题!' }]"
              >
                <a-select v-model:value="formState.subject" placeholder="请选择消息主题" size="large">
                  <a-select-option value="problem">遇到问题</a-select-option>
                  <a-select-option value="suggestion">功能建议</a-select-option>
                  <a-select-option value="cooperation">合作咨询</a-select-option>
                  <a-select-option value="other">其他</a-select-option>
                </a-select>
              </a-form-item>

              <a-form-item
                label="消息内容"
                name="message"
                :rules="[{ required: true, message: '请输入消息内容!' }]"
              >
                <a-textarea
                  v-model:value="formState.message"
                  placeholder="请详细描述您的问题或建议..."
                  :rows="8"
                  :maxlength="500"
                  show-count
                />
              </a-form-item>

              <a-form-item>
                <a-button type="primary" html-type="submit" :loading="submitting" block size="large" class="submit-btn">
                  <SendOutlined /> 提交留言
                </a-button>
              </a-form-item>
            </a-form>
          </a-card>
        </a-col>

        <!-- 常见问题 -->
        <a-col :xs="24" :lg="10">
          <a-card class="faq-card" :bordered="false">
            <template #title>
              <div class="card-title-header">
                <QuestionCircleOutlined class="title-icon" />
                <span>常见问题</span>
              </div>
            </template>
            <a-collapse v-model:activeKey="activeKeys" class="faq-collapse" accordion>
              <a-collapse-panel 
                v-for="(faq, index) in faqList" 
                :key="index.toString()"
                :header="faq.question"
              >
                <p class="faq-answer">{{ faq.answer }}</p>
              </a-collapse-panel>
            </a-collapse>
          </a-card>
        </a-col>
      </a-row>

      <!-- 底部信息区域 -->
      <div class="footer-section">
        <a-card class="info-card" :bordered="false">
          <a-row :gutter="[48, 24]">
            <a-col :xs="24" :md="8">
              <div class="info-item">
                <ClockCircleOutlined class="info-icon" />
                <div class="info-content">
                  <h4>工作时间</h4>
                  <p>周一至周五：9:00 - 18:00</p>
                  <p class="hint">周末及法定节假日休息</p>
                </div>
              </div>
            </a-col>
            <a-col :xs="24" :md="8">
              <div class="info-item">
                <EnvironmentOutlined class="info-icon" />
                <div class="info-content">
                  <h4>办公地址</h4>
                  <p>北京市朝阳区xxx路xxx号</p>
                  <p class="hint">科技创新大厦15层</p>
                </div>
              </div>
            </a-col>
            <a-col :xs="24" :md="8">
              <div class="info-item">
                <GlobalOutlined class="info-icon" />
                <div class="info-content">
                  <h4>响应时间</h4>
                  <p>我们将在24小时内回复</p>
                  <p class="hint">紧急问题请致电咨询</p>
                </div>
              </div>
            </a-col>
          </a-row>
        </a-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { message } from 'ant-design-vue'
import {
  MailOutlined,
  PhoneOutlined,
  MessageOutlined,
  SendOutlined,
  UserOutlined,
  QuestionCircleOutlined,
  ClockCircleOutlined,
  EnvironmentOutlined,
  GlobalOutlined
} from '@ant-design/icons-vue'

// 悬停状态
const hoveredIndex = ref(null)

// 提交状态
const submitting = ref(false)

// 常见问题展开状态
const activeKeys = ref(['0'])

// 快速联系方式
const quickContacts = [
  {
    title: '电子邮箱',
    type: 'email',
    contact: 'bingtangkuai@outlook.com',
    link: 'mailto:bingtangkuai@outlook.com',
    icon: MailOutlined
  },
  {
    title: 'QQ在线',
    type: 'qq',
    contact: '519554072',
    icon: MessageOutlined
  },
  {
    title: '电话咨询',
    type: 'phone',
    contact: '400-xxx-xxxx',
    icon: PhoneOutlined
  }
]

// 常见问题列表
const faqList = [
  {
    question: '如何获取技术支持？',
    answer: '您可以通过邮件、QQ或电话联系我们，技术支持团队将在24小时内回复您的问题。'
  },
  {
    question: '是否提供API接口？',
    answer: '是的，我们提供完整的RESTful API接口，文档可在GitHub仓库中查看。'
  },
  {
    question: '数据更新频率是怎样的？',
    answer: '数据库每日凌晨自动更新，确保您获取到最新的药物信息。'
  },
  {
    question: '如何反馈Bug或建议？',
    answer: '欢迎通过在线留言表单或GitHub Issue提交您的反馈，我们会认真对待每一条建议。'
  },
  {
    question: '是否支持批量查询？',
    answer: '支持，批量查询功能已在开发中，预计下个版本上线。'
  }
]

// 表单状态
const formState = reactive({
  name: '',
  email: '',
  subject: '',
  message: ''
})

// 卡片悬停处理
const handleCardHover = (index) => {
  hoveredIndex.value = index
}

// 表单提交成功
const onFinish = (values) => {
  console.log('表单提交:', values)
  submitting.value = true
  
  // 模拟API调用
  setTimeout(() => {
    message.success('留言提交成功！我们会尽快与您联系')
    submitting.value = false
    // 重置表单
    formState.name = ''
    formState.email = ''
    formState.subject = ''
    formState.message = ''
  }, 1500)
}

// 表单提交失败
const onFinishFailed = (errorInfo) => {
  console.log('提交失败:', errorInfo)
  message.error('请检查表单填写是否完整')
}
</script>

<style scoped>
.contact-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f8faf3 0%, #ffffff 50%, #fef9e6 100%);
  padding: 60px 40px;
  font-family: 'Inter', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.main-container {
  max-width: 1400px;
  margin: 0 auto;
}

/* 页面标题 */
.page-header {
  text-align: center;
  margin-bottom: 60px;
  position: relative;
}

.page-title {
  font-size: 3.5rem;
  font-weight: 800;
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 2px;
  margin: 0 0 20px 0;
  text-shadow: 0 2px 4px rgba(89, 119, 55, 0.1);
}

.page-subtitle {
  font-size: 1.15rem;
  color: #6b7280;
  line-height: 1.8;
  max-width: 700px;
  margin: 0 auto;
  font-weight: 400;
}

/* 快速联系方式 */
.quick-contact-section {
  margin-bottom: 48px;
}

.quick-contact-card {
  border-radius: 20px;
  border: none;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  background: #ffffff;
  overflow: hidden;
  position: relative;
}

.quick-contact-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #597737 0%, #7da058 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.quick-contact-card:hover::before {
  opacity: 1;
}

.quick-contact-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 32px rgba(89, 119, 55, 0.15);
}

:deep(.quick-contact-card .ant-card-body) {
  padding: 32px;
  text-align: center;
}

.card-icon-wrapper {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: linear-gradient(135deg, #f0f7e6 0%, #e8f0d8 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.quick-contact-card:hover .card-icon-wrapper {
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  transform: scale(1.1) rotate(5deg);
}

.card-icon {
  font-size: 2.5rem;
  color: #597737;
  transition: all 0.3s ease;
}

.quick-contact-card:hover .card-icon {
  color: #ffffff;
  transform: scale(1.1);
}

.card-title {
  font-size: 1.3rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0 0 16px 0;
}

.card-content {
  margin: 0;
  line-height: 1.8;
}

.contact-link {
  color: #597737;
  text-decoration: none;
  font-weight: 600;
  font-size: 1.05rem;
  border-bottom: 2px solid transparent;
  transition: all 0.3s ease;
  display: block;
  margin-bottom: 8px;
}

.contact-link:hover {
  border-bottom-color: #597737;
  color: #4a6330;
}

.contact-value {
  display: block;
  font-size: 1.2rem;
  font-weight: 700;
  color: #597737;
  margin-bottom: 8px;
}

.contact-hint {
  display: block;
  font-size: 0.9rem;
  color: #9ca3af;
  line-height: 1.6;
}

/* 主要内容区域 */
.main-content {
  margin-bottom: 48px;
}

.form-card,
.faq-card {
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  background: #ffffff;
  height: 100%;
}

.card-title-header {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 1.25rem;
  font-weight: 700;
  color: #2d3748;
}

.title-icon {
  font-size: 1.5rem;
  color: #597737;
}

:deep(.ant-card-head) {
  border-bottom: 2px solid #f0f7e6;
  padding: 0 32px;
  min-height: 72px;
}

:deep(.ant-card-head-title) {
  padding: 20px 0;
  font-weight: 700;
}

:deep(.ant-card-body) {
  padding: 32px;
}

/* 表单样式 */
.contact-form {
  padding-top: 8px;
}

:deep(.ant-form-item-label > label) {
  font-weight: 600;
  color: #4a5568;
  font-size: 0.95rem;
}

:deep(.ant-input),
:deep(.ant-input-textarea),
:deep(.ant-select-selector) {
  border-radius: 12px;
  transition: all 0.3s ease;
  border: 2px solid #e8e8e8;
}

:deep(.ant-input:hover),
:deep(.ant-input-textarea:hover),
:deep(.ant-select-selector:hover) {
  border-color: #c5d8a8;
}

:deep(.ant-input:focus),
:deep(.ant-input-focused),
:deep(.ant-input-textarea:focus),
:deep(.ant-input-textarea-focused),
:deep(.ant-select-focused .ant-select-selector) {
  border-color: #597737;
  box-shadow: 0 0 0 3px rgba(89, 119, 55, 0.1);
}

:deep(.ant-input-prefix) {
  color: #9ca3af;
  margin-right: 8px;
}

.submit-btn {
  background: linear-gradient(135deg, #597737 0%, #7da058 100%);
  border: none;
  border-radius: 12px;
  font-weight: 600;
  font-size: 1.05rem;
  letter-spacing: 0.5px;
  margin-top: 8px;
  transition: all 0.3s ease;
}

.submit-btn:hover,
.submit-btn:focus {
  background: linear-gradient(135deg, #4a6330 0%, #6b9048 100%);
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(89, 119, 55, 0.3);
}

/* FAQ折叠面板 */
.faq-collapse {
  background: transparent;
  border: none;
}

:deep(.ant-collapse) {
  background: transparent;
  border: none;
}

:deep(.ant-collapse-item) {
  border-radius: 12px;
  margin-bottom: 12px;
  background: #fafbfc;
  border: 1px solid #e8e8e8;
  overflow: hidden;
  transition: all 0.3s ease;
}

:deep(.ant-collapse-item:hover) {
  background: #f0f7e6;
  border-color: #c5d8a8;
}

:deep(.ant-collapse-item-active) {
  background: #ffffff;
  border-color: #597737;
  box-shadow: 0 4px 12px rgba(89, 119, 55, 0.1);
}

:deep(.ant-collapse-header) {
  font-weight: 600;
  color: #2d3748;
  padding: 16px 24px !important;
  border-radius: 12px !important;
}

:deep(.ant-collapse-content) {
  border-top: 1px solid #e8e8e8;
}

:deep(.ant-collapse-content-box) {
  padding: 16px 24px !important;
}

.faq-answer {
  margin: 0;
  color: #6b7280;
  line-height: 1.8;
  font-size: 0.95rem;
}

/* 底部信息区域 */
.footer-section {
  margin-top: 48px;
}

.info-card {
  border-radius: 20px;
  background: linear-gradient(135deg, #f0f7e6 0%, #e8f0d8 100%);
  border: none;
  box-shadow: 0 4px 16px rgba(89, 119, 55, 0.08);
}

.info-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 8px 0;
}

.info-icon {
  font-size: 2.5rem;
  color: #597737;
  flex-shrink: 0;
  margin-top: 4px;
}

.info-content h4 {
  font-size: 1.1rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0 0 8px 0;
}

.info-content p {
  margin: 4px 0;
  color: #4a5568;
  font-size: 0.95rem;
  line-height: 1.6;
}

.info-content .hint {
  color: #9ca3af;
  font-size: 0.85rem;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .contact-page {
    padding: 40px 28px;
  }
  
  .page-title {
    font-size: 2.8rem;
  }
}

@media (max-width: 768px) {
  .contact-page {
    padding: 30px 20px;
  }

  .page-title {
    font-size: 2.2rem;
  }
  
  .page-subtitle {
    font-size: 1rem;
  }
  
  .quick-contact-card {
    margin-bottom: 16px;
  }
  
  :deep(.quick-contact-card .ant-card-body) {
    padding: 24px;
  }
  
  .card-icon-wrapper {
    width: 64px;
    height: 64px;
  }
  
  .card-icon {
    font-size: 2rem;
  }
  
  .main-content {
    flex-direction: column;
  }
  
  .info-item {
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 16px 0;
  }
}
</style>