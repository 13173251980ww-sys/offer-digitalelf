/**
 * @file 测试报告生成脚本 —— 解析 Vitest JSON 输出，生成 Markdown 测试历史报告
 *
 * 关键依赖：
 *   Vitest (MIT) —— 测试框架，输出 JSON 格式结果
 */
import fs from "node:fs";
import path from "node:path";

const latestPath = path.resolve("tests/latest.json");
const historyPath = path.resolve("tests/test-history.json");
const reportPath = path.resolve("tests/test-report.md");

const raw = fs.readFileSync(latestPath, "utf-8");
const result = JSON.parse(raw);

const testTime = new Date(result.startTime).toLocaleString("zh-CN", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
  hour12: false,
});

const rows = result.testResults.flatMap((fileResult) =>
  fileResult.assertionResults.map((test) => ({
    file: fileResult.name.replaceAll("\\", "/"),
    title: test.title,
    status: test.status,
    duration: `${test.duration?.toFixed(2) ?? 0}ms`,
  })),
);

const currentRecord = {
  testTime,
  success: result.success,
  summary: {
    numTotalTestSuites: result.numTotalTestSuites,
    numPassedTestSuites: result.numPassedTestSuites,
    numFailedTestSuites: result.numFailedTestSuites,
    numTotalTests: result.numTotalTests,
    numPassedTests: result.numPassedTests,
    numFailedTests: result.numFailedTests,
  },
  cases: rows,
};

let history = [];

if (fs.existsSync(historyPath)) {
  const historyRaw = fs.readFileSync(historyPath, "utf-8").trim();

  if (historyRaw) {
    history = JSON.parse(historyRaw);
  }
}

history.push(currentRecord);

fs.writeFileSync(historyPath, JSON.stringify(history, null, 2), "utf-8");

const markdown = `# 自动化测试历史报告

${history
  .map((record, index) => {
    const conclusion = record.success ? "通过" : "未通过";

    return `## 第 ${index + 1} 次测试

### 测试概览

- 测试时间：${record.testTime}
- 测试套件总数：${record.summary.numTotalTestSuites}
- 通过套件：${record.summary.numPassedTestSuites}
- 失败套件：${record.summary.numFailedTestSuites}
- 测试用例总数：${record.summary.numTotalTests}
- 通过用例：${record.summary.numPassedTests}
- 失败用例：${record.summary.numFailedTests}
- 测试结论：${conclusion}

### 测试用例明细

| 测试文件 | 测试用例 | 状态 | 耗时 |
|---|---|---|---|
${record.cases
  .map(
    (row) => `| ${row.file} | ${row.title} | ${row.status} | ${row.duration} |`,
  )
  .join("\n")}
`;
  })
  .join("\n")}
`;

fs.writeFileSync(reportPath, markdown, "utf-8");

console.log(`测试历史 JSON 已更新：${historyPath}`);
console.log(`测试历史报告已生成：${reportPath}`);
