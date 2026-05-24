"""
自动化测试执行脚本

使用 pytest 运行测试目录中的所有测试用例，
生成 JSON 格式的测试报告，并调用 append_test_report.py
追加到历史记录并生成 Markdown 测试报告。

关键依赖：
  - pytest (MIT License) - Python 测试框架
  - pytest-json-report (MIT License) - pytest JSON 报告插件

用法：
    python tests/run_test_report.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # 项目根目录
TESTS_DIR = ROOT / "tests"
LATEST_JSON = TESTS_DIR / "latest.json"         # pytest 输出 JSON 报告路径
APPEND_SCRIPT = TESTS_DIR / "append_test_report.py"  # 报告追加脚本

# 第一步：运行 pytest 生成 JSON 报告
subprocess.run(
    [
        sys.executable,
        "-m",
        "pytest",                # pytest 测试运行器 (MIT License)
        str(TESTS_DIR),          # 测试目录
        "--json-report",         # 启用 JSON 报告插件
        f"--json-report-file={LATEST_JSON}",  # 报告输出路径
    ],
    cwd=ROOT,
    check=True,
)

# 第二步：追加到历史记录并生成 Markdown 报告
subprocess.run(
    [
        sys.executable,
        str(APPEND_SCRIPT),
    ],
    cwd=ROOT,
    check=True,
)
