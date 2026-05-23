import { Router } from "express";
import { getByNameHandler } from "./progress.controller.js";

const router = Router();

router.get("/", getByNameHandler);

export default router;
