import tempfile
from pathlib import Path
from unittest.mock import patch

# Import the tool functions directly (not via MCP protocol)
import server


def test_inspect_project_success():
    with tempfile.TemporaryDirectory() as tmpdir:
        Path(tmpdir, "pom.xml").write_text(
            "<project><groupId>com.x</groupId>"
            "<artifactId>app</artifactId>"
            "<version>1.0</version></project>"
        )
        result = server.inspect_project(tmpdir)
    assert result["artifactId"] == "app"
    assert result["groupId"] == "com.x"


def test_inspect_project_missing_pom():
    result = server.inspect_project("/nonexistent/path")
    assert "error" in result


def test_run_maven_missing_pom():
    result = server.run_maven("/nonexistent/path", ["package"])
    assert "error" in result


def test_run_maven_delegates_to_runner():
    expected = {
        "exit_code": 0,
        "duration_s": 1.0,
        "summary": {"status": "SUCCESS", "failed_tests": 0, "build_errors": []},
        "raw_log": "[INFO] BUILD SUCCESS",
    }
    with tempfile.TemporaryDirectory() as tmpdir:
        Path(tmpdir, "pom.xml").write_text("<project/>")
        with patch("server._run_maven", return_value=expected) as mock:
            result = server.run_maven(tmpdir, ["test"], profiles=["dev"], skip_tests=False)
    mock.assert_called_once_with(tmpdir, ["test"], ["dev"], False, None)
    assert result["exit_code"] == 0


def test_get_test_results_delegates():
    expected = {"total": 5, "passed": 5, "failed": 0, "skipped": 0, "suites": []}
    with patch("server.parse_test_results", return_value=expected):
        result = server.get_test_results("/any/path")
    assert result["total"] == 5


def test_get_dependency_tree_delegates():
    expected = {"root": "com.x:app:jar:1.0", "dependencies": []}
    with patch("server.parse_dependency_tree", return_value=expected):
        result = server.get_dependency_tree("/any/path")
    assert result["root"] == "com.x:app:jar:1.0"
