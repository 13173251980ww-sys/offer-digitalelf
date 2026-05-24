/**
 * @file 面试详情控制器
 * @description 处理面试详情查询和报告保存的 HTTP 请求
 * @uses express - HTTP 请求处理
 */
import { summariesService } from './summaries.service.js';

/**
 * 根据 id 查询面试详情
 * @param {import('express').Request} req - 请求对象，需携带 query.id
 * @param {import('express').Response} res - 响应对象
 */
export async function getById(req, res){
    const { id } = req.query;
    const summaries = await summariesService.getById(id || null);
    res.json(summaries);
}

/**
 * 保存或更新面试报告（upsert）
 * @param {import('express').Request} req - 请求对象，body 包含完整的面试数据
 * @param {import('express').Response} res - 响应对象
 */
export async function saveReport(req, res){
    const report = await summariesService.saveReport(req.body);
    res.json(report);
}