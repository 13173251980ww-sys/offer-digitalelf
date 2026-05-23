import { Router } from 'express';
import archivesRoutes from '../modules/archives/archives.routes.js';
import summariesRoutes from "../modules/summaries/summaries.routes.js";
import progressRoutes from "../modules/progress/progress.routes.js";

const router = Router();

router.use('/archives', archivesRoutes);
router.use('/summaries', summariesRoutes);
router.use('/progress', progressRoutes);

export default router;