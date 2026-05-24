/**
 * @file 数据库连接管理
 * @description 封装 MongoDB 连接逻辑，支持外部 MONGO_URI 或自动启动内嵌 MongoDB 实例，并提供断开连接方法
 * @uses mongoose - MongoDB ODM 连接与操作（MIT License）
 * @uses mongodb-memory-server - 无外部依赖时的嵌入式 MongoDB 实例（MIT License）
 */
import mongoose from "mongoose";
import { MongoMemoryServer } from "mongodb-memory-server";
import path from "path";
import fs from "fs";
import { fileURLToPath } from "url";

const DB_NAME = "offer_digital_elf";
const __dirname = path.dirname(fileURLToPath(import.meta.url));

let connected = false; // 防止重复连接
let mongod = null;     // 内嵌 MongoDB 实例引用

/**
 * 连接 MongoDB 数据库
 * @description 优先使用传入的 URI 或环境变量 MONGO_URI，若都不存在则自动启动内嵌 MongoDB 实例
 * @param {string} [uri] - 可选的 MongoDB 连接字符串
 */
export async function connectDB(uri) {
  if (connected) return;

  let mongoUri = uri || process.env.MONGO_URI;

  // 无外部 MongoDB 时，启动内嵌实例并持久化到本地 mongodb-data 目录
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

/**
 * 断开 MongoDB 连接并停止内嵌实例（如有）
 */
export async function disconnectDB() {
  await mongoose.disconnect();
  if (mongod) {
    await mongod.stop();
    mongod = null;
  }
  connected = false;
}
