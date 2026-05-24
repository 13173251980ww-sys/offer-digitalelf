/**
 * @file 岗位搜索 API —— 根据简历搜索匹配岗位
 *
 * 关键依赖：
 *   Axios (MIT) —— 通过 pythonHttp 客户端发送请求
 */
import { pythonHttp } from '@/services/http/http.js'

/** 上传简历并搜索匹配岗位（超时 120 秒） */
export function searchJobs(formData, success, fail) {
  pythonHttp.post('/resume/job-search', formData, success, fail, { timeout: 120000 })
}
