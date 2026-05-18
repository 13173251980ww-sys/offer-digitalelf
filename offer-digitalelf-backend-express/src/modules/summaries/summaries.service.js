import { summariesRepository } from './summaries.repository.js';

export const summariesService = {
    async getById(id = null) {
        return await summariesRepository.getById(id);
    }
};