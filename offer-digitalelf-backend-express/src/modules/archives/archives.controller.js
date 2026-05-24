/**
 * @file 面试档案控制器
 * @description 处理档案相关的 HTTP 请求，调用 Service 层并返回结果
 * @uses express - HTTP 请求处理
 */
import {archivesService} from "./archives.service.js";

/**
 * 获取所有面试档案列表
 * @param {import('express').Request} req - 请求对象
 * @param {import('express').Response} res - 响应对象
 */
export async function getAll(req, res){
    const archives = await archivesService.getAll();
    res.json(archives);
}