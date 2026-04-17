// src/utils/request.js
import axios from 'axios'
import { message } from 'ant-design-vue'

// 创建axios实例
const service = axios.create({
    baseURL: 'http://localhost:5000', // 从环境变量读取
    timeout: 15000 // 请求超时时间
})

// 请求拦截器
service.interceptors.request.use(
    config => {
        config.headers['Content-Type'] = 'application/json'
        return config
    },
    error => {
        // 对请求错误做些什么
        console.log('Request Error:', error)
        return Promise.reject(error)
    }
)

// 响应拦截器
service.interceptors.response.use(
    response => {
        // 直接返回响应数据
        return response
    },
    error => {
        // 处理响应错误
        console.error('Response Error:', error)
        
        if (error.response) {
            // 服务器返回了错误状态码
            const status = error.response.status
            const errorMessage = error.response.data?.error || error.message
            
            switch (status) {
                case 400:
                    message.error('请求参数错误')
                    break
                case 401:
                    message.error('未授权，请登录')
                    break
                case 403:
                    message.error('拒绝访问')
                    break
                case 404:
                    message.error('请求资源不存在')
                    break
                case 500:
                    message.error('服务器内部错误')
                    break
                default:
                    message.error(errorMessage || '请求失败')
            }
        } else if (error.request) {
            // 请求已发出但没有收到响应
            message.error('网络错误，请检查后端服务是否启动')
        } else {
            // 其他错误
            message.error('请求配置错误')
        }
        
        return Promise.reject(error)
    }
)

export default service
