import { nodeHttp } from '@/services/http/http.js'

export function getArchives(success, fail) {
  nodeHttp.get('/archives', {}, success, fail)
}
