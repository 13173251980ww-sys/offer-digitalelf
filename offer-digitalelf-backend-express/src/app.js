/**
 * @file Express 应用入口与配置
 * @description 创建 Express 实例，注册全局中间件（CORS、JSON解析、响应包装、错误处理）和路由
 * @uses express - Web 框架路由与中间件
 * @uses cors - 跨域资源共享中间件（MIT License）
 * @uses dotenv - 环境变量加载
 */
import 'dotenv/config';
import routes from './routes/index.js';
import { responseWrapper } from './middlewares/response_wrapper.js';
import { errorHandler } from './middlewares/error_handler.js';
import { connectDB } from './db/connection.js';
import express from 'express';
import cors from 'cors';

const app = express()
const port = process.env.PORT || 3001

// 全局中间件注册
app.use(cors({ origin: '*', credentials: true }));
app.use(express.json());
app.use(responseWrapper); // 统一响应格式包装
app.use('/api-node', routes);
app.use(errorHandler); // 全局错误处理（须在路由之后注册）

export { app, connectDB, port }
