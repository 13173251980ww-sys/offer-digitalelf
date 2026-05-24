/**
 * @file 面试进度 API —— 查询候选人面试记录和趋势分析
 *
 * 关键依赖：
 *   Axios (MIT) —— 通过 nodeHttp 客户端发送请求
 */
import { nodeHttp } from '@/services/http/http.js'

/** 根据候选人姓名查询面试进度和趋势 */
export function getProgress(name, success, fail) {
  nodeHttp.get('/progress', { name }, success, fail)
}
