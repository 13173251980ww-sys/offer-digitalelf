/**
 * @file 面试总结 API —— 根据会话 ID 获取面试详细总结
 *
 * 关键依赖：
 *   Axios (MIT) —— 通过 nodeHttp 客户端发送请求
 */
import { nodeHttp } from '@/services/http/http.js'

/** 根据面试会话 ID 获取面试总结详情 */
export function getSummaryById(id, success, fail) {
  nodeHttp.get('/summaries', { id }, success, fail)
}
