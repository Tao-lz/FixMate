import axios from 'axios'

// 创建axios示例
const request = axios.create({
    baseURL:'http://localhost:8000/api/v1',
    timeout:10000, // 10秒超时时间
})

// 请求拦截器，每次调用request前会先执行,自动给所有接口带上token
request.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem("token")
        if (token) {
            config.headers.Authorization = `Bearer ${token}`
        }
        return config
    },
    (error) => {
        // 将错误向外抛出，页面可以catch捕获
        return Promise.reject(error)
    }
)

// 响应拦截器，后端数据返回浏览器之后执行,自动处理401错误,跳转登录页
request.interceptors.response.use(  
    (response) => {
        return response
    },
    (error) => {
        if (error.response?.status === 401) {// 可选链 ?. 含义：如果error.response不存在，不会报错
            localStorage.removeItem("token")
            localStorage.removeItem("user")
            window.location.href = "/login"
        }
        return Promise.reject(error)
    }
)
// 导出axios示例
export default request