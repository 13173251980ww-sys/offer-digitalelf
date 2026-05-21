import { Interview } from "../../models/interview.model.js";

export const summariesRepository = {
  async getById(id = null) {
    if (!id) return null;

    const doc = await Interview.findOne({ session_id: id })
      .select("-_id -__v")
      .lean();

    return doc;
  },
};
