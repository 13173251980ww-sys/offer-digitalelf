import routes from './routes/index.js';
import { responseWrapper } from './middlewares/response_wrapper.js';
import { errorHandler } from './middlewares/error_handler.js';
import express, { response } from 'express';

const app = express()
const port = 3001

app.use(responseWrapper);
app.use('/api-node', routes);
app.use(errorHandler);

app.listen(port, () => {
  console.log(`server running at http://localhost:${port}`)
})
