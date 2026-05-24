/**
 * @file 成长进度数据访问层
 * @description 封装按候选人姓名查询历史面试记录的数据库操作
 * @uses mongoose - MongoDB 查询（MIT License）
 */
import { Interview } from "../../models/interview.model.js";

export const progressRepository = {
  /**
   * 根据候选人姓名查询所有面试记录（按时间升序）
   * @param {string} name - 候选人姓名
   * @returns {Promise<Array>} 该候选人的历史面试记录数组
   */
  async getByName(name) {
    if (!name) return [];

    const docs = await Interview.find(
      { "candidate.name": name },
      {
        session_id: 1,
        candidate: 1,
        avg_scores: 1,
        overall_avg: 1,
        emotion_analysis: 1,
        created_at: 1,
      }
    )
      .sort({ created_at: 1 }) // 按时间升序，用于计算趋势
      .lean();

    return docs;
  },
};
