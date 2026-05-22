import { app, connectDB, port } from './app.js'

connectDB().then(() => {
  app.listen(port, () => {
    console.log(`server running at http://localhost:${port}`)
  })
})
