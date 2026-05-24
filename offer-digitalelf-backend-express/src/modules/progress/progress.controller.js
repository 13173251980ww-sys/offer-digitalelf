/**
 * @file 成长进度控制器
 * @description 处理候选人成长进度查询的 HTTP 请求，校验参数并调用 Service 层
 * @uses express - HTTP 请求处理
 */
import { getByName, getProgress } from "./progress.service.js";

/**
 * 根据候选人姓名查询成长进度报告
 * @param {import('express').Request} req - 请求对象，需携带 query.name
 * @param {import('express').Response} res - 响应对象
 */
export async function getByNameHandler(req, res) {
  const { name } = req.query;

  // 参数校验：name 为必填
  if (!name) {
    return res.json({
      code: 0,
      msg: "缺少必填参数 name",
      data: null,
    });
  }

  const reports = await getByName(name);

  // 未找到记录时返回友好提示
  if (!reports || reports.length === 0) {
    return res.json({
      code: 0,
      msg: `未找到 ${name} 的面试记录`,
      data: null,
    });
  }

  const progress = getProgress(reports);
  res.json(progress);
}
