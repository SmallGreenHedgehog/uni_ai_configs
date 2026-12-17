import tomllib
from pathlib import Path

from application.build.builders.codex.mcp import CodexMCPBuilder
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


def test_build_creates_toml_with_mcp_server_section(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    CodexMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".codex" / "config.toml"
    document = tomllib.loads(path.read_text(encoding="utf-8"))
    assert document["mcp_servers"]["docs"]["command"] == "npx"


def test_build_transfers_args_and_env(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    CodexMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".codex" / "config.toml"
    section = tomllib.loads(path.read_text(encoding="utf-8"))["mcp_servers"]["docs"]
    assert section["args"] == ["-y", "@modelcontextprotocol/server-docs"]
    assert section["env"] == {"DOCS_API_KEY": "local-token"}


def test_build_maps_codex_specific_fields(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[create_server()])

    CodexMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".codex" / "config.toml"
    section = tomllib.loads(path.read_text(encoding="utf-8"))["mcp_servers"]["docs"]
    assert section["enabled_tools"] == ["search", "fetch_page"]
    assert section["enabled"] is False
    assert section["startup_timeout_sec"] == 30


def test_build_omits_fields_not_set_in_source(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx")])

    CodexMCPBuilder(tmp_path).build(mcp_config)

    path = tmp_path / ".codex" / "config.toml"
    section = tomllib.loads(path.read_text(encoding="utf-8"))["mcp_servers"]["docs"]
    assert section == {"command": "npx"}


def write_existing_agents_config(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = (
        '[agents.architect]\n'
        'description = "Plans the architecture"\n'
        'prompt = """You plan systems"""\n'
    )
    path.write_text(content, encoding="utf-8")


def test_build_preserves_existing_agent_sections(tmp_path: Path) -> None:
    path = tmp_path / ".codex" / "config.toml"
    write_existing_agents_config(path)
    mcp_config = MCPConfig(servers=[create_server()])

    CodexMCPBuilder(tmp_path).build(mcp_config)

    document = tomllib.loads(path.read_text(encoding="utf-8"))
    assert document["agents"]["architect"]["description"] == "Plans the architecture"
    assert document["agents"]["architect"]["prompt"] == "You plan systems"
    assert document["mcp_servers"]["docs"]["command"] == "npx"


def test_build_does_not_create_sections_for_empty_servers(tmp_path: Path) -> None:
    CodexMCPBuilder(tmp_path).build(MCPConfig())

    path = tmp_path / ".codex" / "config.toml"
    assert not path.exists()
