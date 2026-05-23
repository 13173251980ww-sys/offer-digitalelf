import { getByName, getProgress } from "./progress.service.js";

export async function getByNameHandler(req, res) {
  const { name } = req.query;

  if (!name) {
    return res.json({
      code: 0,
      msg: "缺少必填参数 name",
      data: null,
    });
  }

  const reports = await getByName(name);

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
