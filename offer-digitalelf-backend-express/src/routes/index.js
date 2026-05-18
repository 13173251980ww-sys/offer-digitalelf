import { Router } from 'express';
import archivesRoutes from '../modules/archives/archives.routes.js';
import summariesRoutes from "../modules/summaries/summaries.routes.js";

const router = Router();

router.use('/archives', archivesRoutes);
router.use('/summaries', summariesRoutes);

export default router;