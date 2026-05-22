import mongoose from "mongoose";

const interviewSchema = new mongoose.Schema(
  {
    session_id: { type: String, required: true, unique: true, index: true },
    candidate: {
      name: { type: String, required: true },
      target_role: { type: String, default: "" },
      years_experience: { type: Number, default: null },
      skills: [{ type: String }],
    },
    interview_records: [
      {
        question_no: { type: Number, required: true },
        question: { type: String, required: true },
        answer: { type: String, default: "" },
        scores: {
          score_logic: { type: Number, default: 0 },
          score_tech: { type: Number, default: 0 },
          score_fluency: { type: Number, default: 0 },
          score_coverage: { type: Number, default: 0 },
          score_confidence: { type: Number, default: 0 },
        },
        emotion_notes: { type: String, default: "" },
      },
    ],
    avg_scores: {
      score_logic_avg: { type: Number, default: 0 },
      score_tech_avg: { type: Number, default: 0 },
      score_fluency_avg: { type: Number, default: 0 },
      score_coverage_avg: { type: Number, default: 0 },
      score_confidence_avg: { type: Number, default: 0 },
    },
    overall_avg: { type: Number, default: 0 },
    summary: { type: String, default: "" },
    emotion_analysis: {
      overall_dominant_emotion: { type: String, default: "" },
      emotion_distribution: { type: mongoose.Schema.Types.Mixed, default: {} },
      avg_confidence: { type: Number, default: 0 },
      avg_nervousness: { type: Number, default: 0 },
      avg_engagement: { type: Number, default: 0 },
      comment: { type: String, default: "" },
    },
    created_at: { type: Date, default: Date.now },
  },
  { versionKey: false }
);

export const Interview = mongoose.model("Interview", interviewSchema);
