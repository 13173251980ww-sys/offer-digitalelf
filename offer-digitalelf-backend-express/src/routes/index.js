/**
 * @file API 路由总入口
 * @description 汇总所有子模块路由，挂载到 /api-node 路径下（在 app.js 中指定前缀）
 * @uses express - Router 路由管理
 */
import { Router } from 'express';
import archivesRoutes from '../modules/archives/archives.routes.js';
import summariesRoutes from "../modules/summaries/summaries.routes.js";
import progressRoutes from "../modules/progress/progress.routes.js";

const router = Router();

// 子模块路由挂载
router.use('/archives', archivesRoutes);   // 面试档案列表接口
router.use('/summaries', summariesRoutes); // 面试详情与报告保存接口
router.use('/progress', progressRoutes);   // 候选人成长进度接口

export default router;