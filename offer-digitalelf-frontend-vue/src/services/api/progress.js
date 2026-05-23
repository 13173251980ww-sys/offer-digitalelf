import { nodeHttp } from '@/services/http/http.js'

export function getProgress(name, success, fail) {
  nodeHttp.get('/progress', { name }, success, fail)
}
