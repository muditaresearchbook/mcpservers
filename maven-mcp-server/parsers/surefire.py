import xml.etree.ElementTree as ET
from pathlib import Path


def parse_test_results(project_path: str) -> dict:
    reports_dir = Path(project_path) / "target" / "surefire-reports"
    if not reports_dir.exists():
        return {"error": f"No surefire-reports directory found. Run 'mvn test' first. (looked in {reports_dir})"}

    xml_files = list(reports_dir.glob("*.xml"))
    if not xml_files:
        return {"error": f"No test report XML files found in {reports_dir}"}

    total = passed = failed = skipped = 0
    suites = []

    for xml_file in sorted(xml_files):
        try:
            root = ET.parse(xml_file).getroot()
        except ET.ParseError:
            continue

        s_tests = int(root.get("tests", 0))
        s_failures = int(root.get("failures", 0))
        s_errors = int(root.get("errors", 0))
        s_skipped = int(root.get("skipped", 0))

        total += s_tests
        failed += s_failures + s_errors
        skipped += s_skipped
        passed += s_tests - s_failures - s_errors - s_skipped

        failures = []
        for tc in root.findall("testcase"):
            for tag in ("failure", "error"):
                for el in tc.findall(tag):
                    failures.append({
                        "test": tc.get("name", ""),
                        "message": el.get("message", ""),
                        "stacktrace": (el.text or "").strip(),
                    })

        suites.append({
            "name": root.get("name", xml_file.stem),
            "tests": s_tests,
            "failures": failures,
        })

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "suites": suites,
    }
