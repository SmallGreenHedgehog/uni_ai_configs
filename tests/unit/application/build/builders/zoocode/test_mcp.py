import json
from pathlib import Path

from application.build.builders.zoocode.mcp import ZooCodeMCPBuilder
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


def test_build_creates_roo_mcp_json_with_all_fields(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    ZooCodeMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".roo" / "mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry["command"] == "npx"
    assert entry["args"] == ["-y", "@modelcontextprotocol/server-docs"]
    assert entry["env"] == {"DOCS_API_KEY": "local-token"}
    assert entry["alwaysAllow"] == ["search", "fetch_page"]
    assert entry["disabled"] is True
    assert entry["timeout"] == 30


def test_build_omits_fields_not_set_in_source(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx")])

    ZooCodeMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".roo" / "mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry == {"command": "npx"}


def test_build_omits_null_timeout(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx", timeout=None)])

    ZooCodeMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".roo" / "mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert "timeout" not in entry
    assert None not in entry.values()
