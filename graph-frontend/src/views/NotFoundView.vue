<template>
  <div class="not-found">
    <!-- 背景装饰 -->
    <div class="bg-decoration">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
      <div class="circle circle-3"></div>
    </div>

    <a-result
      status="404"
      title="页面未找到"
      sub-title="抱歉，您访问的页面不存在或已被移除"
      class="custom-result"
    >
      <template #icon>
        <div class="error-icon">
          <QuestionCircleOutlined class="icon-svg" />
        </div>
      </template>
      
      <template #extra>
        <div class="action-buttons">
          <a-button type="primary" size="large" @click="$router.push('/')" class="home-btn">
            <HomeOutlined /> 返回首页
          </a-button>
          <a-button size="large" @click="$router.back()" class="back-btn">
            <ArrowLeftOutlined /> 返回上一页
          </a-button>
        </div>
      </template>
    </a-result>
  </div>
</template>

<script setup>
import { QuestionCircleOutlined, HomeOutlined, ArrowLeftOutlined } from '@ant-design/icons-vue'
</script>

<style scoped>
/* ==========================================================================
   404页面 - 专业美化样式
   ========================================================================== */

.not-found {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-primary) 100%);
  position: relative;
  overflow: hidden;
}

/* 背景装饰 */
.bg-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow: hidden;
  pointer-events: none;
}

.circle {
  position: absolute;
  border-radius: 50%;
  opacity: 0.1;
  animation: float 20s ease-in-out infinite;
}

.circle-1 {
  width: 300px;
  height: 300px;
  background: var(--primary-color);
  top: -100px;
  right: -100px;
  animation-delay: 0s;
}

.circle-2 {
  width: 200px;
  height: 200px;
  background: var(--accent-color);
  bottom: -50px;
  left: -50px;
  animation-delay: 5s;
}

.circle-3 {
  width: 150px;
  height: 150px;
  background: var(--primary-light);
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation-delay: 10s;
}

@keyframes float {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  33% {
    transform: translate(30px, -30px) scale(1.1);
  }
  66% {
    transform: translate(-20px, 20px) scale(0.9);
  }
}

/* 结果组件样式 */
.custom-result {
  position: relative;
  z-index: 1;
  animation: fadeInUp 0.6s ease-out;
}

:deep(.ant-result) {
  padding: var(--spacing-12) var(--spacing-8);
  background: var(--white);
  border-radius: var(--radius-2xl);
  box-shadow: var(--shadow-xl);
}

:deep(.ant-result-icon) {
  margin-bottom: var(--spacing-6);
}

.error-icon {
  width: 120px;
  height: 120px;
  margin: 0 auto;
  background: linear-gradient(135deg, var(--primary-100) 0%, var(--primary-200) 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-lg);
  animation: pulse 2s ease-in-out infinite;
}

.icon-svg {
  font-size: 64px;
  color: var(--primary-color);
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    box-shadow: var(--shadow-lg);
  }
  50% {
    transform: scale(1.05);
    box-shadow: var(--shadow-xl);
  }
}

:deep(.ant-result-title) {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-weight-extrabold);
  color: var(--text-primary);
  margin: var(--spacing-5) 0 var(--spacing-3) 0;
  letter-spacing: -0.5px;
}

:deep(.ant-result-subtitle) {
  font-size: var(--font-size-base);
  color: var(--text-secondary);
  line-height: var(--line-height-relaxed);
  margin-bottom: var(--spacing-6);
}

/* 按钮组 */
.action-buttons {
  display: flex;
  gap: var(--spacing-4);
  justify-content: center;
  flex-wrap: wrap;
  margin-top: var(--spacing-6);
}

.home-btn {
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-semibold);
  padding: 0 var(--spacing-7);
  height: 48px;
  box-shadow: var(--shadow-primary);
  transition: all var(--transition-base);
  display: inline-flex;
  align-items: center;
  gap: var(--spacing-2);
}

.home-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(42, 157, 143, 0.3);
}

.back-btn {
  border-radius: var(--radius-lg);
  font-weight: var(--font-weight-medium);
  padding: 0 var(--spacing-7);
  height: 48px;
  border: 2px solid var(--border-medium);
  transition: all var(--transition-base);
  display: inline-flex;
  align-items: center;
  gap: var(--spacing-2);
}

.back-btn:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

/* 动画 */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* ==========================================================================
   响应式设计
   ========================================================================== */

@media (max-width: 768px) {
  :deep(.ant-result) {
    padding: var(--spacing-8) var(--spacing-5);
  }

  .error-icon {
    width: 100px;
    height: 100px;
  }

  .icon-svg {
    font-size: 48px;
  }

  :deep(.ant-result-title) {
    font-size: var(--font-size-2xl);
  }

  .action-buttons {
    flex-direction: column;
    align-items: stretch;
  }

  .home-btn,
  .back-btn {
    width: 100%;
    justify-content: center;
  }
}
</style>
