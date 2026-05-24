"""
测试报告追加与生成脚本

读取 pytest-json-report 生成的 latest.json 测试结果，
追加到 test-history.json 历史记录中，
并生成 Markdown 格式的自动化测试历史报告 test-report.md。
"""
import json
from datetime import datetime
from pathlib import Path

# 输入输出文件路径
latest_path = Path("tests/latest.json")      # pytest 生成的原始 JSON 报告
history_path = Path("tests/test-history.json")  # 历史测试记录（累积）
report_path = Path("tests/test-report.md")     # 输出的 Markdown 报告


def escape_md(value):
    """转义 Markdown 特殊字符（|、换行等），避免表格格式错乱。"""
    return str(value).replace("|", "\\|").replace("\n", " ")


raw = latest_path.read_text(encoding="utf-8")
result = json.loads(raw)

# 解析测试时间
created = result.get("created")
if created:
    test_time = datetime.fromtimestamp(created).strftime("%Y/%m/%d %H:%M:%S")
else:
    test_time = datetime.now().strftime("%Y/%m/%d %H:%M:%S")

tests = result.get("tests", [])
summary = result.get("summary", {})

# 构建用例明细
rows = []
test_files = set()
failed_files = set()

for test in tests:
    nodeid = test.get("nodeid", "")
    file_name = nodeid.split("::")[0].replace("\\", "/")
    title = "::".join(nodeid.split("::")[1:]) or nodeid
    status = test.get("outcome", "unknown")

    call_info = test.get("call") or {}
    duration_ms = call_info.get("duration", 0) * 1000

    test_files.add(file_name)
    if status not in ("passed", "skipped"):
        failed_files.add(file_name)

    rows.append({
        "file": file_name,
        "title": title,
        "status": status,
        "duration": f"{duration_ms:.2f}ms",
    })

num_total_tests = summary.get("total", len(tests))
num_passed_tests = summary.get("passed", 0)
num_failed_tests = summary.get("failed", 0) + summary.get("error", 0)

# 构建当前测试记录
current_record = {
    "testTime": test_time,
    "success": result.get("exitcode", 1) == 0,
    "summary": {
        "numTotalTestSuites": len(test_files),
        "numPassedTestSuites": len(test_files - failed_files),
        "numFailedTestSuites": len(failed_files),
        "numTotalTests": num_total_tests,
        "numPassedTests": num_passed_tests,
        "numFailedTests": num_failed_tests,
    },
    "cases": rows,
}

# 读取历史记录并追加
history = []

if history_path.exists():
    history_raw = history_path.read_text(encoding="utf-8").strip()
    if history_raw:
        history = json.loads(history_raw)

history.append(current_record)

history_path.write_text(
    json.dumps(history, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

# 生成 Markdown 报告
sections = []

for index, record in enumerate(history, start=1):
    conclusion = "通过" if record["success"] else "未通过"
    summary = record["summary"]

    case_rows = "\n".join(
        f"| {escape_md(row['file'])} | {escape_md(row['title'])} | {escape_md(row['status'])} | {escape_md(row['duration'])} |"
        for row in record["cases"]
    )

    sections.append(f"""## 第 {index} 次测试

### 测试概览

- 测试时间：{record["testTime"]}
- 测试套件总数：{summary["numTotalTestSuites"]}
- 通过套件：{summary["numPassedTestSuites"]}
- 失败套件：{summary["numFailedTestSuites"]}
- 测试用例总数：{summary["numTotalTests"]}
- 通过用例：{summary["numPassedTests"]}
- 失败用例：{summary["numFailedTests"]}
- 测试结论：{conclusion}

### 测试用例明细

| 测试文件 | 测试用例 | 状态 | 耗时 |
|---|---|---|---|
{case_rows}
""")

markdown = "# 自动化测试历史报告\n\n" + "\n".join(sections)

report_path.write_text(markdown, encoding="utf-8")

print(f"测试历史 JSON 已更新：{history_path}")
print(f"测试历史报告已生成：{report_path}")
