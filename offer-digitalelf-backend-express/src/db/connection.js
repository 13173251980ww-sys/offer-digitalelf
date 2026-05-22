import mongoose from "mongoose";

const DB_NAME = "offer_digital_elf";

let connected = false;

export async function connectDB(uri) {
  if (connected) return;

  const mongoUri = uri || process.env.MONGO_URI || "mongodb://localhost:27017";

  try {
    await mongoose.connect(mongoUri, { dbName: DB_NAME });
    connected = true;
    console.log(`[MongoDB] connected: ${mongoUri}/${DB_NAME}`);
  } catch (err) {
    console.error("[MongoDB] connection failed:", err.message);
    process.exit(1);
  }
}
