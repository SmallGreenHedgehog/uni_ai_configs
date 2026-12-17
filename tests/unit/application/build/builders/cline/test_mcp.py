import json
from pathlib import Path

from application.build.builders.cline.mcp import ClineMCPBuilder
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


def test_build_creates_mcp_settings_file(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    ClineMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".cline" / "mcp_settings.json"
    assert path.is_file()


def test_build_maps_cline_specific_fields(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    ClineMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".cline" / "mcp_settings.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry["autoApprove"] == ["search", "fetch_page"]
    assert entry["disabled"] is True
    assert entry["timeout"] == 30


def test_build_omits_fields_not_set_in_source(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx")])

    ClineMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".cline" / "mcp_settings.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry == {"command": "npx"}


def test_build_does_not_create_file_for_empty_servers(tmp_path: Path) -> None:
    ClineMCPBuilder(tmp_path).build(MCPConfig())

    assert not (tmp_path / ".cline" / "mcp_settings.json").exists()
