/**
 * @file 生产环境服务器启动入口
 * @description 连接数据库后启动 Express HTTP 服务器
 * @uses express - Web 框架
 * @uses mongoose - MongoDB ODM 数据库连接（MIT License）
 */
import { app, connectDB, port } from './app.js'

// 先连接数据库，成功后再监听端口
connectDB().then(() => {
  app.listen(port, () => {
    console.log(`server running at http://localhost:${port}`)
  })
})
