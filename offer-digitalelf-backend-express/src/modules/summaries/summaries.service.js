import { summariesRepository } from './summaries.repository.js';

export const summariesService = {
    async getById(id = null) {
        return await summariesRepository.getById(id);
    },

    async saveReport(data) {
        return await summariesRepository.saveReport(data);
    }
};