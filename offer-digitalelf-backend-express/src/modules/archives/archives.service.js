/**
 * @file 面试档案服务层
 * @description 封装档案业务逻辑，在 Controller 和 Repository 之间做数据转换
 */
import {archivesRepository} from "./archives.repository.js";

export const archivesService ={
    /**
     * 获取所有面试档案列表
     * @returns {Promise<Object>} 包含 namelist 数组的对象
     */
    async getAll(){
        return await archivesRepository.getAll();
    }
}