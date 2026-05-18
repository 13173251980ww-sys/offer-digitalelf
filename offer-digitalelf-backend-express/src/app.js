import routes from './routes/index.js';

import express from 'express';

const app = express()
const port = 3001

app.use('/api-node', routes);

app.listen(port, () => {
  console.log(`server running at http://localhost:${port}`)
})
