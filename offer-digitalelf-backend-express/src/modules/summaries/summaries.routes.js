/**
 * @file 面试详情路由
 * @description 定义面试详情查询和报告保存的 API 端点
 * @uses express - Router 路由定义
 */
import { Router } from 'express';
import {getById, saveReport} from "./summaries.controller.js";

const router = Router();

// GET / - 根据 query.id 查询面试详情
router.get('/', getById);
// POST / - 保存/更新面试报告
router.post('/', saveReport);

export default router;