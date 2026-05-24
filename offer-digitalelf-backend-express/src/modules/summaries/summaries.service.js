/**
 * @file 面试详情服务层
 * @description 封装面试详情查询和报告保存的业务逻辑
 */
import { summariesRepository } from './summaries.repository.js';

export const summariesService = {
    /**
     * 根据 session_id 查询面试详情
     * @param {string|null} id - 面试会话 ID
     * @returns {Promise<Object|null>} 面试详情文档或 null
     */
    async getById(id = null) {
        return await summariesRepository.getById(id);
    },

    /**
     * 保存或更新面试报告
     * @param {Object} data - 完整的面试数据对象
     * @returns {Promise<Object>} 保存后的文档
     */
    async saveReport(data) {
        return await summariesRepository.saveReport(data);
    }
};