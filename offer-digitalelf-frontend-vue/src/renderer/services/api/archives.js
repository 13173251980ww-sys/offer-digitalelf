/**
 * @file 面试存档 API —— 获取面试存档列表
 *
 * 关键依赖：
 *   Axios (MIT) —— 通过 nodeHttp 客户端发送请求
 */
import { nodeHttp } from '@/services/http/http.js'

/** 获取面试存档列表 */
export function getArchives(success, fail) {
  nodeHttp.get('/archives', {}, success, fail)
}
