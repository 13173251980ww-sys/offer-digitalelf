/**
 * @file 面试档案数据访问层
 * @description 封装对 Interview 集合的数据库查询操作
 * @uses mongoose - MongoDB 查询（MIT License）
 */
import { Interview } from "../../models/interview.model.js";

export const archivesRepository = {
  /**
   * 获取所有面试档案的摘要列表
   * @description 只查询候选人的姓名、岗位和 session_id，按创建时间倒序排列
   * @returns {Promise<Object>} 包含 namelist 数组，每项为 { name: "姓名 · 岗位", id: session_id }
   */
  async getAll() {
    // 只投影需要的字段，减少数据传输量
    const interviews = await Interview.find(
      {},
      { session_id: 1, "candidate.name": 1, "candidate.target_role": 1 }
    )
      .sort({ created_at: -1 })
      .lean(); // 返回普通 JS 对象而非 Mongoose Document

    return {
      namelist: interviews.map((doc) => ({
        name: `${doc.candidate.name} · ${doc.candidate.target_role}`,
        id: doc.session_id,
      })),
    };
  },
};
