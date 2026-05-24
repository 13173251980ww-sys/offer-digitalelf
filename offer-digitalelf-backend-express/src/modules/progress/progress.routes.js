/**
 * @file 成长进度路由
 * @description 定义候选人成长进度查询的 API 端点
 * @uses express - Router 路由定义
 */
import { Router } from "express";
import { getByNameHandler } from "./progress.controller.js";

const router = Router();

// GET / - 根据 query.name 查询候选人成长进度
router.get("/", getByNameHandler);

export default router;
