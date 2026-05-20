// services/ws_server/websocket.js

class WSClient {
    static instance = null

    static getInstance(url) {
        if (!WSClient.instance) {
            WSClient.instance = new WSClient(url)
        }
        return WSClient.instance
    }

    constructor(url) {
        this.url = url
        this.ws = null

        // 自定义事件池
        this.events = {}

        // 是否手动关闭
        this.manualClose = false

        // 重连次数
        this.reconnectCount = 0

        // 最大重连次数
        this.maxReconnect = 10

        // 心跳
        this.heartbeatTimer = null

        this.connect()
    }

    connect() {
        //   调用的是浏览器提供的 ws_server 客户端
        this.ws = new WebSocket(this.url)

        this.ws.onopen = () => {
            console.log('WebSocket 已连接')

            this.reconnectCount = 0

            this.startHeartbeat()

            this.emitEvent('open')
        }

        this.ws.onmessage = (event) => {
            try {
                const res = JSON.parse(event.data)

                console.log('收到消息:', res)

                /**
                 * res:
                 * {
                 *   code,
                 *   msg,
                 *   data:{
                 *      type,
                 *      content
                 *   }
                 * }
                 */

                switch (res.data.type) {

                    case 'chat-question':
                        this.emitEvent('chat-question', res.data.content)
                        break

                    case 'chat-answer':
                        this.emitEvent('chat-answer', res.data.content)
                        break

                    case 'chat-question-end':
                        this.emitEvent('chat-question-end')
                        break

                    default:
                        console.error('未知消息类型', res)
                }
            } catch (e) {
                console.error('消息解析失败', e)
            }

        }

        this.ws.onerror = (err) => {
            console.error('WebSocket 错误', err)

            this.emitEvent('error', err)
        }

        this.ws.onclose = () => {
            console.log('WebSocket 已关闭')

            this.stopHeartbeat()

            this.emitEvent('close')

            if (!this.manualClose) {
                this.reconnect()
            }
        }
    }

    // 发送消息
    send(type, content) {
        if (this.ws.readyState !== WebSocket.OPEN) {
            console.error('WebSocket 未连接')
            return
        }

        const data = {
            type,
            content
        }

        this.ws.send(JSON.stringify(data))
    }

    // 注册事件
    on(eventName, callback) {
        if (!this.events[eventName]) {
            this.events[eventName] = []
        }

        this.events[eventName].push(callback)
    }

    // 移除事件
    off(eventName, callback) {
        if (!this.events[eventName]) return

        this.events[eventName] =
            this.events[eventName].filter(fn => fn !== callback)
    }

    // 触发事件
    emitEvent(eventName, data) {
        if (!this.events[eventName]) return

        this.events[eventName].forEach(fn => {
            fn(data)
        })
    }

    // 自动重连
    reconnect() {
        if (this.reconnectCount >= this.maxReconnect) {
            console.log('达到最大重连次数')
            return
        }

        this.reconnectCount++

        console.log(`第 ${this.reconnectCount} 次重连...`)

        setTimeout(() => {
            this.connect()
        }, 3000)
    }

    // 心跳检测
    startHeartbeat() {
        this.stopHeartbeat()

        this.heartbeatTimer = setInterval(() => {
            if (this.ws.readyState === WebSocket.OPEN) {
                this.ws.send(JSON.stringify({
                    type: 'ping',
                    content: 'heartbeat'
                }))
            }
        }, 30000)
    }

    stopHeartbeat() {
        if (this.heartbeatTimer) {
            clearInterval(this.heartbeatTimer)
            this.heartbeatTimer = null
        }
    }

    // 关闭连接
    close() {
        this.manualClose = true

        this.stopHeartbeat()

        this.ws.close()
    }
}

const wsClient = WSClient.getInstance((import.meta.env.WEB_SOCKET_URL))

export default wsClient

