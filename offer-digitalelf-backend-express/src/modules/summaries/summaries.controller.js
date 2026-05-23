import { summariesService } from './summaries.service.js';

export async function getById(req, res){
    const { id } = req.query;
    const summaries = await summariesService.getById(id || null);
    res.json(summaries);
}

export async function saveReport(req, res){
    const report = await summariesService.saveReport(req.body);
    res.json(report);
}