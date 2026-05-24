/**
 * @file 面试档案路由
 * @description 定义档案模块的 API 端点
 * @uses express - Router 路由定义
 */
import { Router } from 'express';
import {getAll} from "./archives.controller.js";

const router = Router();

// GET / - 获取所有面试档案的姓名列表
router.get('/',getAll)

export default router;