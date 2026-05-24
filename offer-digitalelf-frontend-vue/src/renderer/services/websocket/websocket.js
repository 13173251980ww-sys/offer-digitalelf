/**
 * @file WebSocket 客户端封装 —— 管理面试实时通信连接
 *
 * 关键依赖：
 *   WebSocket 原生 API
 *
 * 对齐 API 规范: ws://localhost:5000/api-python/ws/interview/{session_id}
 * 服务端 → 客户端单向推送消息: question, answer, score, emotion, end, error, heartbeat, speaking, report
 * 重连策略: 指数退避 1s -> 2s -> 4s -> 8s -> 16s, 最多 5 次
 */

const RECONNECT_SCHEDULE = [1000, 2000, 4000, 8000, 16000]
const MAX_RECONNECT = RECONNECT_SCHEDULE.length

const WS_BASE = import.meta.env.VITE_WEB_SOCKET_URL || '/api-python/ws'

class WSClient {
  constructor() {
    this.ws = null
    this.sessionId = null
    this.events = {}
    this.manualClose = false
    this.reconnectCount = 0
  }

  connect(sessionId) {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }

    this.sessionId = sessionId
    this.manualClose = false
    this.reconnectCount = 0

    const url = `${WS_BASE}/interview/${sessionId}`
    this._open(url)
  }

  _open(url) {
    this.ws = new WebSocket(url)

    this.ws.onopen = () => {
      console.log('[WS] connected:', url)
      this.reconnectCount = 0
      this.emit('open')
    }

    this.ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)

        // 消息格式: { type: "question", data: {...} }
        const { type, data } = msg

        switch (type) {
          case 'question':
          case 'answer':
          case 'score':
          case 'emotion':
          case 'end':
          case 'error':
          case 'heartbeat':
          case 'speaking':
          case 'report':
            if (type !== 'heartbeat') {
              console.log('[WS]', type, data)
            }
            this.emit(type, data)
            break
          default:
            console.warn('[WS] unknown message type:', type, msg)
        }
      } catch (e) {
        console.error('[WS] parse error:', e)
      }
    }

    this.ws.onerror = (err) => {
      console.error('[WS] error:', err)
      this.emit('error', err)
    }

    this.ws.onclose = () => {
      console.log('[WS] closed')
      this.emit('close')

      if (!this.manualClose) {
        this._reconnect()
      }
    }
  }

  _reconnect() {
    if (this.reconnectCount >= MAX_RECONNECT) {
      console.log('[WS] max reconnect reached')
      return
    }

    const delay = RECONNECT_SCHEDULE[this.reconnectCount]
    this.reconnectCount++
    console.log(`[WS] reconnect ${this.reconnectCount}/${MAX_RECONNECT} in ${delay}ms`)

    const url = `${WS_BASE}/interview/${this.sessionId}`
    setTimeout(() => this._open(url), delay)
  }

  on(eventName, callback) {
    if (!this.events[eventName]) {
      this.events[eventName] = []
    }
    this.events[eventName].push(callback)
  }

  off(eventName, callback) {
    if (!this.events[eventName]) return
    this.events[eventName] = this.events[eventName].filter(fn => fn !== callback)
  }

  emit(eventName, data) {
    if (!this.events[eventName]) return
    this.events[eventName].forEach(fn => fn(data))
  }

  close() {
    this.manualClose = true
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
    this.sessionId = null
    this.reconnectCount = 0
  }

  isOpen() {
    return this.ws && this.ws.readyState === WebSocket.OPEN
  }

  send(data) {
    if (this.isOpen()) {
      this.ws.send(JSON.stringify(data))
    } else {
      console.warn('[WS] cannot send, socket not open')
    }
  }
}

const wsClient = new WSClient()

export default wsClient
