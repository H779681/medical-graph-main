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
/**
 * ================================================================================
 * ContactView.vue - 联系我们页面优化（自然和谐版）
 * ================================================================================
 */

.contact-page {
  min-height: 100vh;
  background: linear-gradient(180deg, var(--bg-secondary) 0%, var(--white) 100%);
  padding: var(--spacing-12) var(--spacing-8);
}

.main-container {
  max-width: 1400px;
  margin: 0 auto;
  animation: fadeInUp 0.6s ease-out;
}

/* 页面标题区域 - 应用渐变效果 */
.page-header {
  text-align: center;
  margin-bottom: var(--spacing-12);
}

.page-title {
  font-size: clamp(2.2rem, 5vw, 3.2rem);
  font-weight: var(--font-weight-extrabold);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.5px;
  margin: 0 0 var(--spacing-3) 0;
  animation: titleReveal 0.8s ease-out;
}

@keyframes titleReveal {
  from {
    opacity: 0;
    transform: translateY(-15px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.page-subtitle {
  font-size: var(--font-size-lg);
  color: var(--text-secondary);
  line-height: var(--line-height-relaxed);
  max-width: 700px;
  margin: 0 auto;
}

/* 快速联系方式 - 增强卡片效果 */
.quick-contact-section {
  margin-bottom: var(--spacing-12);
}

.quick-contact-card {
  border-radius: var(--radius-xl);
  border: none;
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  background: var(--white);
  overflow: hidden;
  position: relative;
  height: 100%;
}

.quick-contact-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--primary-gradient);
  opacity: 0;
  transition: opacity var(--transition-base);
}

.quick-contact-card:hover::before {
  opacity: 1;
}

.quick-contact-card:hover {
  transform: translateY(-10px);
  box-shadow: var(--shadow-xl);
}

:deep(.quick-contact-card .ant-card-body) {
  padding: var(--spacing-8);
  text-align: center;
}

.card-icon-wrapper {
  width: 88px;
  height: 88px;
  margin: 0 auto var(--spacing-5);
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--primary-100) 100%);
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-base);
  box-shadow: var(--shadow-sm);
}

.quick-contact-card:hover .card-icon-wrapper {
  background: var(--primary-gradient);
  transform: scale(1.12) rotate(8deg);
  box-shadow: var(--shadow-primary);
}

.card-icon {
  font-size: 2.8rem;
  color: var(--primary-color);
  transition: all var(--transition-base);
}

.quick-contact-card:hover .card-icon {
  color: var(--white);
  transform: scale(1.1);
}

.card-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-4) 0;
  transition: color var(--transition-fast);
}

.quick-contact-card:hover .card-title {
  color: var(--primary-color);
}

.card-content {
  margin: 0;
  line-height: var(--line-height-relaxed);
}

.contact-link {
  color: var(--primary-color);
  text-decoration: none;
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-base);
  border-bottom: 2px solid transparent;
  transition: all var(--transition-base);
  display: block;
  margin-bottom: var(--spacing-2);
}

.contact-link:hover {
  border-bottom-color: var(--primary-color);
  color: var(--primary-dark);
}

.contact-value {
  display: block;
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-bold);
  color: var(--primary-color);
  margin-bottom: var(--spacing-2);
}

.contact-hint {
  display: block;
  font-size: var(--font-size-sm);
  color: var(--text-tertiary);
  line-height: var(--line-height-relaxed);
}

/* 主要内容区域 - 优化卡片样式 */
.main-content {
  margin-bottom: var(--spacing-12);
}

.form-card,
.faq-card {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
  background: var(--white);
  height: 100%;
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
}

.form-card:hover,
.faq-card:hover {
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

.card-title-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
}

.title-icon {
  font-size: 1.6rem;
  color: var(--primary-color);
}

:deep(.ant-card-head) {
  border-bottom: 2px solid var(--primary-100);
  padding: 0 var(--spacing-8);
  min-height: 76px;
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--white) 100%);
}

:deep(.ant-card-head-title) {
  padding: var(--spacing-5) 0;
  font-weight: var(--font-weight-bold);
}

:deep(.ant-card-body) {
  padding: var(--spacing-8);
}

/* 表单样式 - 优化输入框和按钮 */
.contact-form {
  padding-top: var(--spacing-2);
}

:deep(.ant-form-item-label > label) {
  font-weight: var(--font-weight-semibold);
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
}

:deep(.ant-input),
:deep(.ant-input-textarea),
:deep(.ant-select-selector) {
  border-radius: var(--radius-lg);
  transition: all var(--transition-fast);
  border: 2px solid var(--border-color);
  padding: var(--spacing-3) var(--spacing-4);
}

:deep(.ant-input:hover),
:deep(.ant-input-textarea:hover),
:deep(.ant-select-selector:hover) {
  border-color: var(--primary-light);
}

:deep(.ant-input:focus),
:deep(.ant-input-focused),
:deep(.ant-input-textarea:focus),
:deep(.ant-input-textarea-focused),
:deep(.ant-select-focused .ant-select-selector) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(89, 119, 55, 0.12);
}

:deep(.ant-input-prefix) {
  color: var(--text-tertiary);
  margin-right: var(--spacing-2);
}

.submit-btn {
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-base);
  letter-spacing: 0.5px;
  margin-top: var(--spacing-2);
  transition: all var(--transition-base);
  box-shadow: var(--shadow-primary);
  height: 48px;
}

.submit-btn:hover,
.submit-btn:focus {
  background: linear-gradient(135deg, var(--primary-dark) 0%, var(--primary-color) 100%);
  transform: translateY(-3px);
  box-shadow: var(--shadow-lg);
}

/* FAQ折叠面板 - 优化交互效果 */
.faq-collapse {
  background: transparent;
  border: none;
}

:deep(.ant-collapse) {
  background: transparent;
  border: none;
}

:deep(.ant-collapse-item) {
  border-radius: var(--radius-lg);
  margin-bottom: var(--spacing-3);
  background: var(--bg-secondary);
  border: 1px solid var(--border-light);
  overflow: hidden;
  transition: all var(--transition-base);
}

:deep(.ant-collapse-item:hover) {
  background: var(--primary-50);
  border-color: var(--primary-light);
}

:deep(.ant-collapse-item-active) {
  background: var(--white);
  border-color: var(--primary-color);
  box-shadow: var(--shadow-md);
}

:deep(.ant-collapse-header) {
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
  padding: var(--spacing-4) var(--spacing-6) !important;
  border-radius: var(--radius-lg) !important;
  font-size: var(--font-size-base);
}

:deep(.ant-collapse-content) {
  border-top: 1px solid var(--border-light);
}

:deep(.ant-collapse-content-box) {
  padding: var(--spacing-4) var(--spacing-6) !important;
}

.faq-answer {
  margin: 0;
  color: var(--text-secondary);
  line-height: var(--line-height-relaxed);
  font-size: var(--font-size-sm);
}

/* 底部信息区域 - 增强渐变背景 */
.footer-section {
  margin-top: var(--spacing-12);
}

.info-card {
  border-radius: var(--radius-xl);
  background: linear-gradient(135deg, var(--primary-50) 0%, var(--accent-50) 100%);
  border: 1px solid var(--border-light);
  box-shadow: var(--shadow-md);
}

.info-item {
  display: flex;
  align-items: flex-start;
  gap: var(--spacing-4);
  padding: var(--spacing-2) 0;
  transition: all var(--transition-fast);
}

.info-item:hover {
  transform: translateX(4px);
}

.info-icon {
  font-size: 2.8rem;
  color: var(--primary-color);
  flex-shrink: 0;
  margin-top: var(--spacing-1);
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
}

.info-content h4 {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin: 0 0 var(--spacing-2) 0;
}

.info-content p {
  margin: var(--spacing-1) 0;
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
  line-height: var(--line-height-relaxed);
}

.info-content .hint {
  color: var(--text-tertiary);
  font-size: var(--font-size-xs);
}

/* 响应式设计 - 优化移动端体验 */
@media (max-width: 1024px) {
  .contact-page {
    padding: var(--spacing-10) var(--spacing-7);
  }
  
  .page-title {
    font-size: 2.8rem;
  }
}

@media (max-width: 768px) {
  .contact-page {
    padding: var(--spacing-8) var(--spacing-5);
  }

  .page-title {
    font-size: 2.2rem;
  }
  
  .page-subtitle {
    font-size: var(--font-size-base);
  }
  
  .quick-contact-card {
    margin-bottom: var(--spacing-4);
  }
  
  :deep(.quick-contact-card .ant-card-body) {
    padding: var(--spacing-6);
  }
  
  .card-icon-wrapper {
    width: 72px;
    height: 72px;
  }
  
  .card-icon {
    font-size: 2.2rem;
  }
  
  .main-content {
    flex-direction: column;
  }
  
  .info-item {
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: var(--spacing-4) 0;
  }
}

@media (max-width: 480px) {
  .contact-page {
    padding: var(--spacing-6) var(--spacing-4);
  }
  
  .page-title {
    font-size: 1.8rem;
  }
  
  .page-subtitle {
    font-size: var(--font-size-sm);
  }
  
  :deep(.ant-card-body) {
    padding: var(--spacing-5);
  }
  
  .card-icon-wrapper {
    width: 64px;
    height: 64px;
  }
  
  .card-icon {
    font-size: 2rem;
  }
}
</style>
