import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Antd from 'ant-design-vue'
import App from './App.vue'
import router from './router'
import 'ant-design-vue/dist/reset.css'
import './assets/design-system.css'  // 导入自然和谐的设计系统
import './assets/main.less'
import './assets/button-styles.less'  // 导入按钮样式
import './assets/dark-mode.less'    // 导入深色模式样式

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(Antd)

app.mount('#app')
