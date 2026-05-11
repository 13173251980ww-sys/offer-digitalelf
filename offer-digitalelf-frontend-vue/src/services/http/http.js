import axios from 'axios'
import Message from "@/components/message.js";

/**
 * 创建 axios 实例
 */
const instance = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL, // Vite 的环境变量
    // baseURL: '/api',
    timeout: 10000, // 超时 10s
    withCredentials: true, //允许在跨域请求中携带本地的 Cookies
})

/**
 * 请求拦截器
 * 在发出请求前统一处理
 */
instance.interceptors.request.use(
    (req) => {
        console.log('[请求拦截] 请求配置:', req)
        return req
    },
    (err) => {
        console.error('[请求拦截] 请求错误:', err)
        return Promise.reject(err)
    },
)

/**
 * 响应拦截器
 * 在收到响应后统一处理
 */
instance.interceptors.response.use(
    (res) => {

        const data = res.data

        // 判断业务状态码
        if (data.code !== '00000') {
            console.error('[响应拦截] 业务错误:', data.message || '请求失败')
            Message.error(data.msg, 3000)
        }

        return data
    },
    (err) => {

        const data = err.response.data

        if (err.response && err.response.status === 401) {
            console.error('[响应拦截] 网络错误中的 401:', err.message)
        } else {
            console.error('[响应拦截] 业务错误:', err || '请求失败')
            if (data.msg) {
                Message.error(data.msg, 3000)
            } else {
                Message.error(err.message, 3000)
            }
        }

        return data
    },
)

/**
 * @typedef {Object} ApiResponse 接口统一响应体
 * @property {string} code 响应状态
 * @property {string} msg 响应信息
 * @property {any} data 响应数据
 */

/**
 * HTTP GET 请求
 * @param {string} url 请求的 URL
 * @param {Object} [params={}] 请求的数据
 * @param success 请求成功执行的逻辑
 * @param fail 请求失败执行的逻辑
 * @param {Object} [options={}] 请求的其他配置选项
 */
export const httpGet = (url, params = {}, success, fail, options = {}) => {
    instance
        .get(url, {
            params,
            ...options,
        })
        .then((res) => {
            // noinspection JSUnresolvedReference
            if (res.code === '00000' && success) success(res)
            else if (fail) fail(res)
        })
        .catch((error) => console.error(error))
}

/**
 * 封装 POST 请求
 * @param {string} url 请求的 URL
 * @param {Object} [data={}] 请求的数据
 * @param success 请求成功执行的逻辑
 * @param fail 请求失败执行的逻辑
 * @param {Object} [options={}] 请求的其他配置选项
 */
export const httpPost = (url, data = {}, success, fail, options = {}) => {
    instance
        .post(url, data, {
            ...options,
        })
        .then((res) => {
            // noinspection JSUnresolvedReference
            if (res.code === '00000' && success) success(res)
            else if (fail) fail(res)
        })
        .catch((error) => console.error(error))
}

/**
 * 封装 PUT 请求
 * @param {string} url 请求的 URL
 * @param {Object} [data={}] 请求的数据
 * @param success 请求成功执行的逻辑
 * @param fail 请求失败执行的逻辑
 * @param {Object} [options={}] 请求的其他配置选项
 */
export const httpPut = (url, data = {}, success, fail, options = {}) => {
    instance
        .put(url, data, {
            ...options,
        })
        .then((res) => {
            // noinspection JSUnresolvedReference
            if (res.code === '00000' && success) success(res)
            else if (fail) fail(res)
        })
        .catch((error) => console.error(error))
}

/**
 * 封装 DELETE 请求
 * @param {string} url 请求的 URL
 * @param {Object} [params={}] 请求的参数，通常是查询字符串（query parameters）
 * @param success 请求成功执行的逻辑
 * @param fail 请求失败执行的逻辑
 * @param {Object} [options={}] 请求的其他配置选项
 */
export const httpDelete = (url, params = {}, success, fail, options = {}) => {
    instance
        .delete(url, {
            params,
            ...options,
        })
        .then((res) => {
            // noinspection JSUnresolvedReference
            if (res.code === '00000' && success) success(res)
            else if (fail) fail(res)
        })
        .catch((error) => console.error(error))
}
