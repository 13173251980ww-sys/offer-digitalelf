/**
 * @file 开发环境一键启动脚本
 * @description 启动内存 MongoDB 实例、插入模拟种子数据，然后启动 Express 服务，方便本地开发和调试
 * @usage node src/dev-server.js
 * @uses mongodb-memory-server - 嵌入式 MongoDB 内存实例（MIT License）
 * @uses mongoose - MongoDB ODM 对象建模（MIT License）
 * @uses express - Web 框架
 */
import { MongoMemoryServer } from "mongodb-memory-server";
import mongoose from "mongoose";
import { app, connectDB } from "./app.js";

const PORT = process.env.PORT || 3001;

// 种子数据：3 位模拟候选人的面试档案
const seedData = [
  {
    session_id: "a1b2c3d4e5f6a7b8",
    candidate: { name: "张三", target_role: "Java开发工程师", years_experience: 3, skills: ["Java", "Spring Boot", "Redis", "MySQL"] },
    interview_records: [
      {
        question_no: 1,
        question: "请介绍一下你的项目经验",
        answer: "我在项目中主要负责后端研发，使用 Java Spring Boot 完成了订单系统和支付模块的开发，在 Redis 缓存方面也有实践经验。",
        scores: { score_logic: 85, score_tech: 80, score_fluency: 90, score_coverage: 75, score_confidence: 88 },
        emotion_notes: "回答流畅，表达清晰",
      },
      {
        question_no: 2,
        question: "Redis 缓存一致性怎么解决",
        answer: "采用 Cache Aside 模式，写操作时先更新数据库再删除缓存，高并发场景考虑延迟双删。",
        scores: { score_logic: 80, score_tech: 85, score_fluency: 78, score_coverage: 82, score_confidence: 75 },
        emotion_notes: "技术细节回答较好",
      },
    ],
    avg_scores: { score_logic_avg: 82.5, score_tech_avg: 82.5, score_fluency_avg: 84.0, score_coverage_avg: 78.5, score_confidence_avg: 81.5 },
    overall_avg: 81.8,
    summary: "候选人具备较强 Java 后端开发能力，在订单系统、Redis 缓存方面有真实项目经验。",
    emotion_analysis: { overall_dominant_emotion: "专注", emotion_distribution: {}, avg_confidence: 0.7, avg_nervousness: 0.25, avg_engagement: 0.8, comment: "整体情绪稳定" },
  },
  {
    session_id: "b2c3d4e5f6a7b8c9",
    candidate: { name: "李四", target_role: "前端开发工程师", years_experience: 2, skills: ["Vue.js", "TypeScript", "React"] },
    interview_records: [
      {
        question_no: 1,
        question: "Vue 响应式原理说一下",
        answer: "Vue3 使用 Proxy 替代了 Object.defineProperty，实现了对对象操作的全面拦截，配合 Effect 收集依赖和触发更新。",
        scores: { score_logic: 90, score_tech: 88, score_fluency: 85, score_coverage: 80, score_confidence: 90 },
        emotion_notes: "对原理理解透彻",
      },
    ],
    avg_scores: { score_logic_avg: 90.0, score_tech_avg: 88.0, score_fluency_avg: 85.0, score_coverage_avg: 80.0, score_confidence_avg: 90.0 },
    overall_avg: 86.6,
    summary: "候选人对 Vue 响应式原理有深入理解，能以清晰的方式表达复杂概念。",
    emotion_analysis: { overall_dominant_emotion: "自信", emotion_distribution: {}, avg_confidence: 0.85, avg_nervousness: 0.1, avg_engagement: 0.75, comment: "自信从容" },
  },
  {
    session_id: "c3d4e5f6a7b8c9d0",
    candidate: { name: "王五", target_role: "全栈开发工程师", years_experience: 5, skills: ["Node.js", "React", "PostgreSQL", "Docker", "AWS"] },
    interview_records: [
      {
        question_no: 1,
        question: "微服务架构优缺点",
        answer: "优点是各服务独立部署迭代快、技术栈灵活。缺点是分布式事务复杂、网络延迟增加、运维成本高。",
        scores: { score_logic: 92, score_tech: 85, score_fluency: 88, score_coverage: 90, score_confidence: 85 },
        emotion_notes: "综合分析能力强",
      },
    ],
    avg_scores: { score_logic_avg: 92.0, score_tech_avg: 85.0, score_fluency_avg: 88.0, score_coverage_avg: 90.0, score_confidence_avg: 85.0 },
    overall_avg: 88.0,
    summary: "5年全栈经验，对系统架构有整体视角。",
    emotion_analysis: { overall_dominant_emotion: "自信", emotion_distribution: {}, avg_confidence: 0.8, avg_nervousness: 0.1, avg_engagement: 0.85, comment: "经验丰富" },
  },
];

/**
 * 初始化内存 MongoDB、连接数据库、插入种子数据并启动服务
 */
async function main() {
  // 创建内存 MongoDB 实例
  const mongoServer = await MongoMemoryServer.create();
  const uri = mongoServer.getUri();
  console.log(`[dev] MongoDB 内存实例启动: ${uri}`);

  await connectDB(uri);

  // 清空旧数据并插入种子数据
  const db = mongoose.connection.db;
  await db.collection("interviews").deleteMany({});
  await db.collection("interviews").insertMany(seedData);
  console.log(`[dev] 已插入 ${seedData.length} 条模拟数据`);

  app.listen(PORT, () => {
    console.log(`[dev] Express 已启动: http://localhost:${PORT}`);
    console.log("");
    console.log("  Apifox 测试:");
    console.log(`    GET http://localhost:${PORT}/api-node/archives`);
    console.log(`    GET http://localhost:${PORT}/api-node/summaries?id=a1b2c3d4e5f6a7b8`);
    console.log(`    GET http://localhost:${PORT}/api-node/summaries?id=b2c3d4e5f6a7b8c9`);
    console.log("");
    console.log("  按 Ctrl+C 停止");
  });
}

main().catch((err) => {
  console.error("[dev] 启动失败:", err);
  process.exit(1);
});
