import { pythonHttp } from '@/services/http/http.js'

export function searchJobs(formData, success, fail) {
  pythonHttp.post('/resume/job-search', formData, success, fail, { timeout: 120000 })
}
