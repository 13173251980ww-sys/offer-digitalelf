/**
 * @file 简历优化 API —— 上传简历并获取 AI 优化建议
 *
 * 关键依赖：
 *   Axios (MIT) —— 通过 pythonHttp 客户端发送请求
 */
import { pythonHttp } from '@/services/http/http.js'

/** 上传简历并获取优化建议（超时 120 秒） */
export function optimizeResume(formData, success, fail) {
  pythonHttp.post('/resume/optimize', formData, success, fail, { timeout: 120000 })
}
