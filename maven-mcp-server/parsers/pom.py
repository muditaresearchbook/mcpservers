import xml.etree.ElementTree as ET
from pathlib import Path

_NS = "http://maven.apache.org/POM/4.0.0"


def parse_pom(project_path: str) -> dict:
    pom_file = Path(project_path) / "pom.xml"
    if not pom_file.exists():
        return {"error": f"No pom.xml found at {project_path}"}

    try:
        tree = ET.parse(pom_file)
    except ET.ParseError as e:
        return {"error": f"Failed to parse pom.xml: {e}"}

    root = tree.getroot()

    def text(tag: str) -> str:
        el = root.find(f"{{{_NS}}}{tag}")
        if el is None:
            el = root.find(tag)
        return (el.text or "").strip() if el is not None else ""

    def child_texts(container_tag: str, child_tag: str) -> list[str]:
        container = root.find(f"{{{_NS}}}{container_tag}")
        if container is None:
            container = root.find(container_tag)
        if container is None:
            return []
        children = container.findall(f"{{{_NS}}}{child_tag}")
        if not children:
            children = container.findall(child_tag)
        return [
            (el.text or "").strip()
            for el in children
            if el.text
        ]

    profiles_el = root.find(f"{{{_NS}}}profiles")
    if profiles_el is None:
        profiles_el = root.find("profiles")
    profiles = []
    if profiles_el is not None:
        for p in profiles_el:
            id_el = p.find(f"{{{_NS}}}id")
            if id_el is None:
                id_el = p.find("id")
            if id_el is not None and id_el.text:
                profiles.append(id_el.text.strip())

    deps_el = root.find(f"{{{_NS}}}dependencies")
    if deps_el is None:
        deps_el = root.find("dependencies")
    dependencies = []
    if deps_el is not None:
        for dep in deps_el:
            def dep_text(tag: str) -> str:
                el = dep.find(f"{{{_NS}}}{tag}")
                if el is None:
                    el = dep.find(tag)
                return (el.text or "").strip() if el is not None else ""
            dependencies.append({
                "groupId": dep_text("groupId"),
                "artifactId": dep_text("artifactId"),
                "version": dep_text("version"),
                "scope": dep_text("scope") or "compile",
            })

    return {
        "groupId": text("groupId"),
        "artifactId": text("artifactId"),
        "version": text("version"),
        "packaging": text("packaging") or "jar",
        "modules": child_texts("modules", "module"),
        "profiles": profiles,
        "dependencies": dependencies,
    }
