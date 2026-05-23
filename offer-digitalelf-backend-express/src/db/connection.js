import mongoose from "mongoose";
import { MongoMemoryServer } from "mongodb-memory-server";
import path from "path";
import fs from "fs";
import { fileURLToPath } from "url";

const DB_NAME = "offer_digital_elf";
const __dirname = path.dirname(fileURLToPath(import.meta.url));

let connected = false;
let mongod = null;

export async function connectDB(uri) {
  if (connected) return;

  let mongoUri = uri || process.env.MONGO_URI;

  if (!mongoUri) {
    const dbPath = path.resolve(__dirname, "../../mongodb-data");
    fs.mkdirSync(dbPath, { recursive: true });
    mongod = await MongoMemoryServer.create({
      instance: { dbPath, storageEngine: "wiredTiger" },
    });
    mongoUri = mongod.getUri();
    process.env.MONGO_URI = mongoUri;
    console.log(`[MongoDB] embedded server started: ${mongoUri}`);
  }

  try {
    await mongoose.connect(mongoUri, { dbName: DB_NAME });
    connected = true;
    console.log(`[MongoDB] connected: ${mongoUri}${DB_NAME}`);
  } catch (err) {
    console.error("[MongoDB] connection failed:", err.message);
    process.exit(1);
  }
}

export async function disconnectDB() {
  await mongoose.disconnect();
  if (mongod) {
    await mongod.stop();
    mongod = null;
  }
  connected = false;
}
