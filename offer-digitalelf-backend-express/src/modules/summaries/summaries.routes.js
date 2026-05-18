import { Router } from 'express';
import {getById} from "./summaries.controller.js";

const router = Router();

router.get('/', getById);

export default router;