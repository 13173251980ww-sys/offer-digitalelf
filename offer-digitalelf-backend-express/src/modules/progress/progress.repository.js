import { Interview } from "../../models/interview.model.js";

export const progressRepository = {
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
      .sort({ created_at: 1 })
      .lean();

    return docs;
  },
};
