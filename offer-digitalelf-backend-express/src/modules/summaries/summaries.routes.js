import { Router } from 'express';
import {getById, saveReport} from "./summaries.controller.js";

const router = Router();

router.get('/', getById);
router.post('/', saveReport);

export default router;