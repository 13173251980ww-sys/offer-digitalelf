import {archivesService} from "./archives.service.js";

export async function getAll(req, res){
    const archives = await archivesService.getAll();
    res.json(archives);
}