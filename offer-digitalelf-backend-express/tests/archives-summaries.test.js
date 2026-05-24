/**
 * @file 面试档案与详情接口集成测试
 * @description 使用内存 MongoDB 对 archives 和 summaries API 端点进行端到端测试
 * @uses jest - JavaScript 测试框架（MIT License）
 * @uses supertest - HTTP 请求测试库（MIT License）
 * @uses mongodb-memory-server - 测试用嵌入式 MongoDB（MIT License）
 * @uses mongoose - MongoDB ODM（MIT License）
 */
import { describe, it, expect, beforeAll, afterAll } from "@jest/globals";
import request from "supertest";
import mongoose from "mongoose";
import { MongoMemoryServer } from "mongodb-memory-server";
import { app, connectDB } from "../src/app.js";

let mongoServer;

// 测试用种子数据：2 条模拟候选人面试记录
const seedData = [
  {
    session_id: "test-archives-001",
    candidate: { name: "测试用户A", target_role: "Java工程师", skills: ["Java"] },
    interview_records: [
      {
        question_no: 1,
        question: "测试题目",
        answer: "测试回答",
        scores: { score_logic: 80, score_tech: 80, score_fluency: 80, score_coverage: 80, score_confidence: 80 },
        emotion_notes: "",
      },
    ],
    avg_scores: { score_logic_avg: 80, score_tech_avg: 80, score_fluency_avg: 80, score_coverage_avg: 80, score_confidence_avg: 80 },
    overall_avg: 80,
    summary: "测试用户A综合表现",
    emotion_analysis: {
      overall_dominant_emotion: "专注",
      emotion_distribution: {},
      avg_confidence: 0.7,
      avg_nervousness: 0.2,
      avg_engagement: 0.8,
      comment: "",
    },
  },
  {
    session_id: "test-archives-002",
    candidate: { name: "测试用户B", target_role: "前端工程师", skills: ["Vue"] },
    interview_records: [
      {
        question_no: 1,
        question: "测试题目B",
        answer: "测试回答B",
        scores: { score_logic: 90, score_tech: 90, score_fluency: 90, score_coverage: 90, score_confidence: 90 },
        emotion_notes: "",
      },
    ],
    avg_scores: { score_logic_avg: 90, score_tech_avg: 90, score_fluency_avg: 90, score_coverage_avg: 90, score_confidence_avg: 90 },
    overall_avg: 90,
    summary: "测试用户B综合表现",
    emotion_analysis: {
      overall_dominant_emotion: "自信",
      emotion_distribution: {},
      avg_confidence: 0.9,
      avg_nervousness: 0.1,
      avg_engagement: 0.9,
      comment: "",
    },
  },
];

// 在所有测试前：启动内存 MongoDB、连接数据库并插入种子数据
beforeAll(async () => {
  mongoServer = await MongoMemoryServer.create();
  const uri = mongoServer.getUri();
  await connectDB(uri);

  const db = mongoose.connection.db;
  const col = db.collection("interviews");
  await col.insertMany(seedData);
}, 60000);

// 在所有测试后：断开数据库连接并停止内存 MongoDB 实例
afterAll(async () => {
  await mongoose.disconnect();
  if (mongoServer) {
    await mongoServer.stop();
  }
});

// 面试档案接口测试套件
describe("GET /api-node/archives", () => {
  it("应返回包含 namelist 数组的 JSON", async () => {
    const res = await request(app).get("/api-node/archives");

    expect(res.status).toBe(200);
    expect(res.body.code).toBe("1");
    expect(res.body.data).toBeDefined();
    expect(Array.isArray(res.body.data.namelist)).toBe(true);
  });

  it("namelist 中每项应有 name 和 id 字段", async () => {
    const res = await request(app).get("/api-node/archives");

    for (const item of res.body.data.namelist) {
      expect(item).toHaveProperty("name");
      expect(item).toHaveProperty("id");
      expect(typeof item.name).toBe("string");
      expect(typeof item.id).toBe("string");
    }
  });

  it("应包含测试插入的两条记录", async () => {
    const res = await request(app).get("/api-node/archives");

    const ids = res.body.data.namelist.map((i) => i.id);
    expect(ids).toContain("test-archives-001");
    expect(ids).toContain("test-archives-002");
  });

  it("name 格式应为 '姓名 · 岗位'", async () => {
    const res = await request(app).get("/api-node/archives");

    const item = res.body.data.namelist.find(
      (i) => i.id === "test-archives-001"
    );
    expect(item.name).toBe("测试用户A · Java工程师");
  });
});

// 面试详情接口测试套件
describe("GET /api-node/summaries", () => {
  it("应返回指定 id 的完整面试详情", async () => {
    const res = await request(app).get("/api-node/summaries?id=test-archives-001");

    expect(res.status).toBe(200);
    expect(res.body.code).toBe("1");
    expect(res.body.data).toBeDefined();
    expect(res.body.data.session_id).toBe("test-archives-001");
  });

  it("详情应包含 candidate 字段", async () => {
    const res = await request(app).get("/api-node/summaries?id=test-archives-001");

    expect(res.body.data.candidate).toBeDefined();
    expect(res.body.data.candidate.name).toBe("测试用户A");
    expect(res.body.data.candidate.target_role).toBe("Java工程师");
  });

  it("详情应包含 interview_records 数组", async () => {
    const res = await request(app).get("/api-node/summaries?id=test-archives-001");

    expect(Array.isArray(res.body.data.interview_records)).toBe(true);
    expect(res.body.data.interview_records.length).toBeGreaterThan(0);
  });

  it("详情应包含 avg_scores 和 overall_avg", async () => {
    const res = await request(app).get("/api-node/summaries?id=test-archives-001");

    expect(res.body.data.avg_scores).toBeDefined();
    expect(typeof res.body.data.overall_avg).toBe("number");
  });

  it("详情应包含 emotion_analysis", async () => {
    const res = await request(app).get("/api-node/summaries?id=test-archives-001");

    expect(res.body.data.emotion_analysis).toBeDefined();
    expect(res.body.data.emotion_analysis.overall_dominant_emotion).toBe("专注");
  });

  it("查询不存在的 id 应返回 data=null", async () => {
    const res = await request(app).get("/api-node/summaries?id=nonexistent-id");

    expect(res.status).toBe(200);
    expect(res.body.data).toBeNull();
  });

  it("不传 id 应返回 null", async () => {
    const res = await request(app).get("/api-node/summaries");

    expect(res.status).toBe(200);
    expect(res.body.data).toBeNull();
  });
});
