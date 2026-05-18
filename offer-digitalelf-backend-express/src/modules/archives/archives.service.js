import {archivesRepository} from "./archives.repository.js";

export const archivesService ={
    async getAll(){
        return await archivesRepository.getAll();
    }
}