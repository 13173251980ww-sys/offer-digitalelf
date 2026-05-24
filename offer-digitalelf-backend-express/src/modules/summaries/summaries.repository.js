/**
 * @file 面试详情数据访问层
 * @description 封装对 Interview 集合的单条查询和 upsert 操作
 * @uses mongoose - MongoDB 查询与更新（MIT License）
 */
import { Interview } from "../../models/interview.model.js";

export const summariesRepository = {
  /**
   * 根据 session_id 查询单条面试详情
   * @param {string|null} id - 会话唯一标识，为 null 时直接返回 null
   * @returns {Promise<Object|null>} 完整面试文档（不含 _id 和 __v）
   */
  async getById(id = null) {
    if (!id) return null;

    const doc = await Interview.findOne({ session_id: id })
      .select("-_id -__v") // 排除 Mongoose 自动字段
      .lean();

    return doc;
  },

  /**
   * 保存或更新面试报告（upsert）
   * @description 以 session_id 为唯一键，存在则更新，不存在则插入
   * @param {Object} data - 完整的面试数据
   * @returns {Promise<Object>} 操作后的文档
   */
  async saveReport(data) {
    const doc = await Interview.findOneAndUpdate(
      { session_id: data.session_id },
      {
        session_id: data.session_id,
        candidate: data.candidate,
        interview_records: data.interview_records,
        avg_scores: data.avg_scores,
        overall_avg: data.overall_avg,
        summary: data.summary,
        emotion_analysis: data.emotion_analysis,
        created_at: new Date(),
      },
      { upsert: true, new: true, setDefaultsOnInsert: true } // upsert: 存在则更新，不存在则插入
    );
    return doc;
  },
};
