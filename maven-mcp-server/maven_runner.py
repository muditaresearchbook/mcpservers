import subprocess
import time
import re
from typing import Optional

DEFAULT_TIMEOUT = 600


def run_maven(
    project_path: str,
    goals: list[str],
    profiles: Optional[list[str]] = None,
    skip_tests: bool = False,
    properties: Optional[dict[str, str]] = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> dict:
    cmd = ["mvn"] + goals
    if profiles:
        cmd.append(f"-P{','.join(profiles)}")
    if skip_tests:
        cmd.append("-DskipTests")
    if properties:
        for k, v in properties.items():
            cmd.append(f"-D{k}={v}")

    start = time.time()
    try:
        result = subprocess.run(
            cmd,
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        return {"error": "mvn not found on PATH"}
    except subprocess.TimeoutExpired:
        return {"error": f"Maven build timed out after {timeout}s"}

    duration = round(time.time() - start, 2)
    raw_log = result.stdout + result.stderr

    return {
        "exit_code": result.returncode,
        "duration_s": duration,
        "summary": {
            "status": "SUCCESS" if result.returncode == 0 else "FAILURE",
            "failed_tests": _count_failed_tests(raw_log),
            "build_errors": _extract_build_errors(raw_log),
        },
        "raw_log": raw_log,
    }


def _extract_build_errors(log: str) -> list[str]:
    return [
        line[7:].strip()
        for line in log.splitlines()
        if line.startswith("[ERROR]")
    ]


def _count_failed_tests(log: str) -> int:
    match = re.search(r"Tests run: \d+, Failures: (\d+)", log)
    return int(match.group(1)) if match else 0
