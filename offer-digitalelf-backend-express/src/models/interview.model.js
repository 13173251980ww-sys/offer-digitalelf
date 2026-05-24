/**
 * @file 面试档案数据模型
 * @description 定义 Interview 集合的 Mongoose Schema，包含候选人信息、面试记录、评分、情绪分析等字段
 * @uses mongoose - MongoDB ODM Schema 定义与模型注册（MIT License）
 */
import mongoose from "mongoose";

// 面试档案 Schema：一次完整的面试会话包含候选人信息、多轮问答记录、评分与情绪分析
const interviewSchema = new mongoose.Schema(
  {
    session_id: { type: String, required: true, unique: true, index: true }, // 会话唯一标识
    candidate: { // 候选人基本信息
      name: { type: String, required: true },
      target_role: { type: String, default: "" },
      years_experience: { type: Number, default: null },
      skills: [{ type: String }],
    },
    interview_records: [ // 面试问答记录列表
      {
        question_no: { type: Number, required: true },
        question: { type: String, required: true },
        answer: { type: String, default: "" },
        scores: { // 该题各维度得分（0-100）
          score_logic: { type: Number, default: 0 },      // 逻辑思维
          score_tech: { type: Number, default: 0 },       // 技术能力
          score_fluency: { type: Number, default: 0 },    // 语言表达
          score_coverage: { type: Number, default: 0 },   // 知识覆盖
          score_confidence: { type: Number, default: 0 }, // 自信程度
        },
        emotion_notes: { type: String, default: "" }, // 该题情绪备注
      },
    ],
    avg_scores: { // 所有题目各维度平均分
      score_logic_avg: { type: Number, default: 0 },
      score_tech_avg: { type: Number, default: 0 },
      score_fluency_avg: { type: Number, default: 0 },
      score_coverage_avg: { type: Number, default: 0 },
      score_confidence_avg: { type: Number, default: 0 },
    },
    overall_avg: { type: Number, default: 0 }, // 综合平均分
    summary: { type: String, default: "" }, // 面试综合评语
    emotion_analysis: { // 整场面试情绪分析
      overall_dominant_emotion: { type: String, default: "" },
      emotion_distribution: { type: mongoose.Schema.Types.Mixed, default: {} },
      avg_confidence: { type: Number, default: 0 },
      avg_nervousness: { type: Number, default: 0 },
      avg_engagement: { type: Number, default: 0 },
      comment: { type: String, default: "" },
    },
    created_at: { type: Date, default: Date.now },
  },
  { versionKey: false } // 禁用 __v 版本字段
);

export const Interview = mongoose.model("Interview", interviewSchema);
