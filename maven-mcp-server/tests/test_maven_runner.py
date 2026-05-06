import subprocess
from unittest.mock import patch, MagicMock
from maven_runner import run_maven, _extract_build_errors, _count_failed_tests


def _mock_result(returncode=0, stdout="[INFO] BUILD SUCCESS\n", stderr=""):
    r = MagicMock()
    r.returncode = returncode
    r.stdout = stdout
    r.stderr = stderr
    return r


def test_successful_build():
    with patch("maven_runner.subprocess.run", return_value=_mock_result()):
        result = run_maven("/fake/project", ["package"])
    assert result["exit_code"] == 0
    assert result["summary"]["status"] == "SUCCESS"
    assert result["summary"]["failed_tests"] == 0
    assert "BUILD SUCCESS" in result["raw_log"]
    assert "duration_s" in result


def test_failed_build():
    with patch("maven_runner.subprocess.run", return_value=_mock_result(
        returncode=1, stdout="", stderr="[ERROR] compilation error\n"
    )):
        result = run_maven("/fake/project", ["compile"])
    assert result["exit_code"] == 1
    assert result["summary"]["status"] == "FAILURE"
    assert "compilation error" in result["summary"]["build_errors"]


def test_mvn_not_found():
    with patch("maven_runner.subprocess.run", side_effect=FileNotFoundError):
        result = run_maven("/fake/project", ["package"])
    assert "error" in result
    assert "mvn not found" in result["error"]


def test_timeout():
    with patch("maven_runner.subprocess.run",
               side_effect=subprocess.TimeoutExpired("mvn", 600)):
        result = run_maven("/fake/project", ["package"])
    assert "error" in result
    assert "timed out" in result["error"]


def test_profiles_appended():
    with patch("maven_runner.subprocess.run", return_value=_mock_result()) as mock_run:
        run_maven("/fake/project", ["test"], profiles=["dev", "ci"])
    cmd = mock_run.call_args[0][0]
    assert "-Pdev,ci" in cmd


def test_skip_tests_flag():
    with patch("maven_runner.subprocess.run", return_value=_mock_result()) as mock_run:
        run_maven("/fake/project", ["package"], skip_tests=True)
    cmd = mock_run.call_args[0][0]
    assert "-DskipTests" in cmd


def test_properties_appended():
    with patch("maven_runner.subprocess.run", return_value=_mock_result()) as mock_run:
        run_maven("/fake/project", ["test"], properties={"test": "MyTest", "foo": "bar"})
    cmd = mock_run.call_args[0][0]
    assert "-Dtest=MyTest" in cmd
    assert "-Dfoo=bar" in cmd


def test_extract_build_errors():
    log = "[INFO] Building...\n[ERROR] Compilation failed\n[ERROR] Symbol not found\n"
    assert _extract_build_errors(log) == ["Compilation failed", "Symbol not found"]


def test_extract_build_errors_empty():
    assert _extract_build_errors("[INFO] BUILD SUCCESS\n") == []


def test_count_failed_tests():
    log = "Tests run: 10, Failures: 3, Errors: 0, Skipped: 1"
    assert _count_failed_tests(log) == 3


def test_count_failed_tests_zero():
    assert _count_failed_tests("[INFO] BUILD SUCCESS") == 0
