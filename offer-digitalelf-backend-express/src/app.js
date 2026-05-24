import 'dotenv/config';
import routes from './routes/index.js';
import { responseWrapper } from './middlewares/response_wrapper.js';
import { errorHandler } from './middlewares/error_handler.js';
import { connectDB } from './db/connection.js';
import express from 'express';
import cors from 'cors';

const app = express()
const port = process.env.PORT || 3001

app.use(cors({ origin: '*', credentials: true }));
app.use(express.json());
app.use(responseWrapper);
app.use('/api-node', routes);
app.use(errorHandler);

export { app, connectDB, port }
