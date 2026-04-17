<template>
  <div class="contact-page">
    <div class="main-container">
      <!-- 页面标题区域 -->
      <div class="page-header">
        <h1 class="page-title">联系我们</h1>
        <p class="page-subtitle">如果您在使用过程中遇到任何问题，或者有任何建议，欢迎通过以下方式联系我们</p>
      </div>

      <!-- 联系表单 -->
      <div class="content-section form-section">
        <a-card title="在线留言" class="form-card">
          <a-form
            :model="formState"
            name="contactForm"
            @finish="onFinish"
            @finishFailed="onFinishFailed"
            layout="vertical"
          >
            <a-row :gutter="24">
              <a-col :xs="24" :sm="12">
                <a-form-item
                  label="姓名"
                  name="name"
                  :rules="[{ required: true, message: '请输入您的姓名!' }]"
                >
                  <a-input v-model:value="formState.name" placeholder="请输入您的姓名" />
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
                  <a-input v-model:value="formState.email" placeholder="请输入您的邮箱" />
                </a-form-item>
              </a-col>
            </a-row>

            <a-form-item
              label="主题"
              name="subject"
              :rules="[{ required: true, message: '请输入消息主题!' }]"
            >
              <a-input v-model:value="formState.subject" placeholder="请输入消息主题" />
            </a-form-item>

            <a-form-item
              label="消息内容"
              name="message"
              :rules="[{ required: true, message: '请输入消息内容!' }]"
            >
              <a-textarea
                v-model:value="formState.message"
                placeholder="请详细描述您的问题或建议..."
                :rows="6"
                :maxlength="500"
                show-count
              />
            </a-form-item>

            <a-form-item>
              <a-button type="primary" html-type="submit" :loading="submitting" block size="large">
                <SendOutlined /> 提交留言
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>
      </div>

      <!-- 关注我们的整合区域 -->
      <a-card class="follow-us-card" title="关注我们">
        <!-- 联系方式 -->
        <div class="contact-info-section">
          <a-row :gutter="[24, 24]">
            <a-col :xs="24" :sm="8" v-for="(card, index) in contactCards" :key="index">
              <div class="contact-item" @mouseenter="handleCardHover(index)" @mouseleave="handleCardHover(null)">
                <div class="contact-icon">
                  <component :is="card.icon" />
                </div>
                <div class="contact-details">
                  <h4 class="contact-title">{{ card.title }}</h4>
                  <p class="contact-text">
                    <span v-if="card.type === 'email'">
                      <a :href="card.link" class="contact-link">{{ card.contact }}</a>
                    </span>
                    <span v-else-if="card.type === 'qq'">
                      {{ card.contact }}
                    </span>
                    <span v-else-if="card.type === 'phone'">
                      {{ card.contact }}
                    </span>
                  </p>
                  <p class="work-time" v-if="card.type === 'phone'">工作时间：周一至周五 9:00-18:00</p>
                </div>
              </div>
            </a-col>
          </a-row>
        </div>
      </a-card>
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
  SendOutlined
} from '@ant-design/icons-vue'

// 提交状态
const submitting = ref(false)

// 联系卡片数据
const contactCards = [
  {
    title: '电子邮箱',
    type: 'email',
    contact: 'bingtangkuai@outlook.com',
    link: 'mailto:bingtangkuai@outlook.com',
    icon: MailOutlined
  },
  {
    title: 'QQ联系',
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

// 表单状态
const formState = reactive({
  name: '',
  email: '',
  subject: '',
  message: ''
})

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
}
</script>

<style scoped>
.contact-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fef9e6 0%, #ffffff 100%);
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
}

.page-title {
  font-size: 3rem;
  font-weight: 700;
  color: #597737;
  letter-spacing: 2px;
  margin: 0 0 16px 0;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #6b7280;
  line-height: 1.8;
  max-width: 800px;
  margin: 0 auto;
}

.contact-link {
  color: #597737;
  text-decoration: none;
  font-weight: 500;
  border-bottom: 1px solid transparent;
  transition: all 0.3s ease;
}

.contact-link:hover {
  border-bottom-color: #597737;
}

.work-time {
  display: block;
  margin-top: 8px;
  font-size: 0.9rem;
  color: #9ca3af;
}

/* 内容区域 */
.content-section {
  margin-bottom: 48px;
}

.form-section {
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.form-card {
  border-radius: 16px;
}

:deep(.ant-card-head) {
  border-bottom: 2px solid #e8e8e8;
  padding: 0 24px;
  min-height: 64px;
}

:deep(.ant-card-head-title) {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  padding: 16px 0;
}

:deep(.ant-card-body) {
  padding: 24px;
}

/* 表单样式 */
:deep(.ant-form-item-label > label) {
  font-weight: 500;
  color: #4a5568;
}

:deep(.ant-input),
:deep(.ant-input-textarea) {
  border-radius: 8px;
  transition: all 0.3s ease;
}

:deep(.ant-input:focus),
:deep(.ant-input-focused),
:deep(.ant-input-textarea:focus),
:deep(.ant-input-textarea-focused) {
  border-color: #597737;
  box-shadow: 0 0 0 2px rgba(89, 119, 55, 0.1);
}

:deep(.ant-btn-primary) {
  background: #597737;
  border-color: #597737;
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.3s ease;
}

:deep(.ant-btn-primary:hover),
:deep(.ant-btn-primary:focus) {
  background: #4a6330;
  border-color: #4a6330;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(89, 119, 55, 0.3);
}

/* 关注我们的整合卡片 */
.follow-us-card {
  border-radius: 16px;
}

/* 联系方式区域 */
.contact-info-section {
  padding: 24px;
}

.contact-item {
  display: flex;
  align-items: center;
  padding: 16px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.contact-item:hover {
  background: #f8fafc;
}

.contact-icon {
  margin-right: 16px;
}

.contact-icon svg {
  width: 24px;
  height: 24px;
  color: #597737;
}

.contact-details {
  text-align: left;
}

.contact-title {
  font-size: 1rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 4px 0;
}

.contact-text {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .contact-page {
    padding: 40px 28px;
  }
  
  .page-title {
    font-size: 2.5rem;
  }
}

@media (max-width: 768px) {
  .contact-page {
    padding: 30px 20px;
  }

  .page-title {
    font-size: 2rem;
  }
  
  .page-subtitle {
    font-size: 1rem;
  }
  
  .contact-item {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }
  
  .contact-details {
    text-align: center;
  }
}
</style>