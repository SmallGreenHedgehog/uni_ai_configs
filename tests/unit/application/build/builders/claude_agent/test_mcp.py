import json
from pathlib import Path

from application.build.builders.claude_agent.mcp import ClaudeAgentMCPBuilder
from entities import MCPConfig, MCPServer


def create_server(**overrides: object) -> MCPServer:
    values: dict[str, object] = {
        "name": "docs",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-docs"],
        "env": {"DOCS_API_KEY": "local-token"},
    }
    values.update(overrides)
    server = MCPServer(**values)
    return server


def test_build_creates_mcp_json_with_server_command(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    ClaudeAgentMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".mcp.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    assert document["mcpServers"]["docs"]["command"] == "npx"


def test_build_transfers_args_and_env(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    ClaudeAgentMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry["args"] == ["-y", "@modelcontextprotocol/server-docs"]
    assert entry["env"] == {"DOCS_API_KEY": "local-token"}


def test_build_does_not_create_file_for_empty_servers(tmp_path: Path) -> None:
    ClaudeAgentMCPBuilder(tmp_path).build(MCPConfig())

    assert not (tmp_path / ".mcp.json").exists()


def test_build_omits_always_allow_and_disabled(tmp_path: Path) -> None:
    server = create_server(allowed_tools=["search"], disabled=True, timeout=30)
    mcp_config = MCPConfig(servers=[server])

    ClaudeAgentMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert "alwaysAllow" not in entry
    assert "disabled" not in entry


def test_build_omits_fields_not_set_in_source(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx")])

    ClaudeAgentMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".mcp.json"
    entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["docs"]
    assert entry == {"command": "npx"}
