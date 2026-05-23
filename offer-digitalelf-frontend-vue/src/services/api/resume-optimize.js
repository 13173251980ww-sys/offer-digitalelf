import { pythonHttp } from '@/services/http/http.js'

export function optimizeResume(formData, success, fail) {
  pythonHttp.post('/resume/optimize', formData, success, fail, { timeout: 120000 })
}
