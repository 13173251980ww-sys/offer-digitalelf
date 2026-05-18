import { summariesService } from './summaries.service.js';

export async function getById(req, res){
    const { id } = req.query;
    const summaries = await summariesService.getById(id ? parseInt(id) : null);
    res.json(summaries);
}