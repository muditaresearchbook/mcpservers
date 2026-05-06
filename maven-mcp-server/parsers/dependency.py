import re
import subprocess
from pathlib import Path


def parse_dependency_tree(project_path: str) -> dict:
    if not (Path(project_path) / "pom.xml").exists():
        return {"error": f"No pom.xml found at {project_path}"}

    try:
        result = subprocess.run(
            ["mvn", "dependency:tree", "-DoutputType=text"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except FileNotFoundError:
        return {"error": "mvn not found on PATH"}
    except subprocess.TimeoutExpired:
        return {"error": "dependency:tree timed out after 120s"}

    if result.returncode != 0:
        return {"error": f"dependency:tree failed: {result.stderr[:500]}"}

    return _parse_tree_output(result.stdout)


def _parse_tree_output(output: str) -> dict:
    root_id = None
    # stack entries: (depth, node_dict)
    stack: list[tuple[int, dict]] = []
    top_level: list[dict] = []

    artifact_re = re.compile(
        r"\[INFO\] ([\|+\\\- ]*)([\w.\-]+:[\w.\-]+:\w+:[\w.\-]+(?::[\w]+)?)"
    )

    for line in output.splitlines():
        m = artifact_re.match(line)
        if not m:
            continue
        prefix, artifact = m.group(1), m.group(2)
        depth = len(re.findall(r"[|+\\]", prefix))
        node: dict = {"id": artifact, "children": []}

        if depth == 0:
            root_id = artifact
        elif depth == 1:
            top_level.append(node)
            stack = [(1, node)]
        else:
            while stack and stack[-1][0] >= depth:
                stack.pop()
            if stack:
                stack[-1][1]["children"].append(node)
            stack.append((depth, node))

    return {"root": root_id, "dependencies": top_level}
