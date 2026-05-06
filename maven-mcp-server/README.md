# Maven MCP Server

A Python MCP server that exposes Maven build lifecycle tools to Claude Code.

## Requirements

- Python 3.10+
- `mvn` on your PATH
- `pip install fastmcp` (or `pip install -e .` from this directory)

## Installation

```bash
pip install -e .
```

## Claude Code Configuration

Add to your project's `.claude/settings.json` (or `~/.claude/settings.json` for global):

```json
{
  "mcpServers": {
    "maven": {
      "command": "python",
      "args": ["/absolute/path/to/maven-mcp-server/server.py"]
    }
  }
}
```

Restart Claude Code after editing settings.

## Available Tools

| Tool | Description |
|------|-------------|
| `inspect_project(project_path)` | Read pom.xml metadata |
| `run_maven(project_path, goals, ...)` | Run lifecycle phases |
| `get_test_results(project_path)` | Parse surefire test reports |
| `get_dependency_tree(project_path)` | Structured dependency tree |

## Example Usage in Claude Code

> "Build my project at ~/projects/my-app and tell me why the tests are failing"

Claude will call `inspect_project`, then `run_maven(["test"])`, then `get_test_results` to diagnose failures.
