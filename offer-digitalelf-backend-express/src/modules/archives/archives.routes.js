import { Router } from 'express';
import {getAll} from "./archives.controller.js";

const router = Router();

router.get('/',getAll)

export default router;