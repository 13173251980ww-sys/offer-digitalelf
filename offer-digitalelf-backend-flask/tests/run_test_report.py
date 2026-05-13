import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = ROOT / "tests"
LATEST_JSON = TESTS_DIR / "latest.json"
APPEND_SCRIPT = TESTS_DIR / "append_test_report.py"

subprocess.run(
    [
        sys.executable,
        "-m",
        "pytest",
        str(TESTS_DIR),
        "--json-report",
        f"--json-report-file={LATEST_JSON}",
    ],
    cwd=ROOT,
    check=True,
)

subprocess.run(
    [
        sys.executable,
        str(APPEND_SCRIPT),
    ],
    cwd=ROOT,
    check=True,
)
