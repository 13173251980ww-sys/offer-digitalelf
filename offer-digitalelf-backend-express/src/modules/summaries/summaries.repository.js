import { Interview } from "../../models/interview.model.js";

export const summariesRepository = {
  async getById(id = null) {
    if (!id) return null;

    const doc = await Interview.findOne({ session_id: id })
      .select("-_id -__v")
      .lean();

    return doc;
  },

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
      { upsert: true, new: true, setDefaultsOnInsert: true }
    );
    return doc;
  },
};
