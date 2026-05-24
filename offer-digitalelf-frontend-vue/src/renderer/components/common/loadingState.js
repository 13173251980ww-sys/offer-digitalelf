/**
 * @file 全局路由加载状态管理
 *
 * 关键依赖：
 *   Vue 3 (MIT) —— Composition API (ref)
 */
import { ref } from 'vue'

/** 路由跳转的全局 loading 状态 */
export const isRouteLoading = ref(false)
export const routeLoadingText = ref('加载中...')

export function shouldShowLoading(fromPath, toPath) {
  if (!fromPath || !toPath) return false
  return fromPath !== toPath
}
