import json
from pathlib import Path

from application.build.builders.openhands.mcp import OpenHandsMCPBuilder
from entities import MCPConfig, MCPServer


def create_server(**overrides: object) -> MCPServer:
    values: dict[str, object] = {
        "name": "docs",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-docs"],
        "env": {"DOCS_API_KEY": "local-token"},
        "allowed_tools": ["search", "fetch_page"],
        "disabled": True,
        "timeout": 30,
    }
    values.update(overrides)
    server = MCPServer(**values)
    return server


def test_build_creates_openhands_mcp_json(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    OpenHandsMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".openhands" / "mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry["command"] == "npx"
    assert entry["args"] == ["-y", "@modelcontextprotocol/server-docs"]
    assert entry["env"] == {"DOCS_API_KEY": "local-token"}
    assert entry["timeout"] == 30


def test_build_omits_always_allow_and_disabled(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    OpenHandsMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".openhands" / "mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert "alwaysAllow" not in entry
    assert "disabled" not in entry


def test_build_omits_fields_not_set_in_source(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx")])

    OpenHandsMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".openhands" / "mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry == {"command": "npx"}
