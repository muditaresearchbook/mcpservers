from pathlib import Path
from fastmcp import FastMCP
from maven_runner import run_maven as _run_maven
from parsers.pom import parse_pom
from parsers.surefire import parse_test_results
from parsers.dependency import parse_dependency_tree

mcp = FastMCP("maven-build-server")


@mcp.tool()
def inspect_project(project_path: str) -> dict:
    """Read pom.xml and return project metadata: groupId, artifactId, version,
    packaging, modules, profiles, and top-level dependencies."""
    if not (Path(project_path) / "pom.xml").exists():
        return {"error": f"No pom.xml found at {project_path}"}
    return parse_pom(project_path)


@mcp.tool()
def run_maven(
    project_path: str,
    goals: list[str],
    profiles: list[str] | None = None,
    skip_tests: bool = False,
    properties: dict[str, str] | None = None,
) -> dict:
    """Run Maven lifecycle goals (e.g. ['clean', 'package']).
    Returns exit_code, duration_s, summary (status/failed_tests/build_errors), and raw_log."""
    if not (Path(project_path) / "pom.xml").exists():
        return {"error": f"No pom.xml found at {project_path}"}
    return _run_maven(project_path, goals, profiles, skip_tests, properties)


@mcp.tool()
def get_test_results(project_path: str) -> dict:
    """Parse surefire-reports XML after running 'mvn test'.
    Returns total/passed/failed/skipped counts and per-suite failure details."""
    return parse_test_results(project_path)


@mcp.tool()
def get_dependency_tree(project_path: str) -> dict:
    """Run mvn dependency:tree and return a structured tree of direct and transitive dependencies."""
    return parse_dependency_tree(project_path)


if __name__ == "__main__":
    mcp.run()
