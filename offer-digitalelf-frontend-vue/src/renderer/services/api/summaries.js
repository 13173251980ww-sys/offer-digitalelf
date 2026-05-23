import { nodeHttp } from '@/services/http/http.js'

export function getSummaryById(id, success, fail) {
  nodeHttp.get('/summaries', { id }, success, fail)
}
