import { Interview } from "../../models/interview.model.js";

export const archivesRepository = {
  async getAll() {
    const interviews = await Interview.find(
      {},
      { session_id: 1, "candidate.name": 1, "candidate.target_role": 1 }
    )
      .sort({ created_at: -1 })
      .lean();

    return {
      namelist: interviews.map((doc) => ({
        name: `${doc.candidate.name} · ${doc.candidate.target_role}`,
        id: doc.session_id,
      })),
    };
  },
};
