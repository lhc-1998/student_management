import axios from 'axios'

// 创建axios实例
const service = axios.create({
  baseURL: 'http://127.0.0.1:8001', // 后端API地址
  timeout: 10000, // 请求超时时间
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
service.interceptors.request.use(
  config => {
    // 可以在这里添加token等认证信息
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  response => {
    const res = response.data
    // 统一处理响应
    if (res.code === 200) {
      return res
    } else {
      // 错误处理
      console.error('响应错误:', res.message)
      return Promise.reject(new Error(res.message || 'Error'))
    }
  },
  error => {
    // 处理422验证错误
    if (error.response && error.response.status === 422) {
      console.error('验证错误:', error.response.data)
      return Promise.reject(new Error('参数验证错误'))
    }
    console.error('响应错误:', error)
    return Promise.reject(error)
  }
)

export default service