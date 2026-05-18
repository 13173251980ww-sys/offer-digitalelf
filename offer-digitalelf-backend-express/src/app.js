import routes from './routes/index.js';
import { responseWrapper } from './middlewares/response_wrapper.js';
import { errorHandler } from './middlewares/error_handler.js';
import express, { response } from 'express';

const app = express()
const port = 3001

app.use(express.json()); //Express内置的中间件用于解析JSON请求体
app.use(responseWrapper); //自定义的中间件用于统一响应格式
app.use('/api-node', routes);
app.use(errorHandler); //错误异常全局处理器

app.listen(port, () => {
  console.log(`server running at http://localhost:${port}`)
})
