import json
from pathlib import Path

from infrastructure.repositories import JsonMCPConfigRepository


def write_mcp_json(agents_dir: Path, servers: dict[str, dict]) -> None:
    path = agents_dir / "mcp.json"
    path.write_text(json.dumps({"mcpServers": servers}), encoding="utf-8")


def test_get_mcp_config_reads_servers_and_fields(tmp_path: Path) -> None:
    servers = {
        "docs": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-docs"],
            "env": {"DOCS_API_KEY": "local-token"},
            "alwaysAllow": ["search", "fetch_page"],
            "disabled": True,
            "timeout": 30,
        }
    }
    write_mcp_json(tmp_path, servers)
    repository = JsonMCPConfigRepository(tmp_path)

    mcp_config = repository.get_mcp_config()

    assert len(mcp_config.servers) == 1
    server = mcp_config.servers[0]
    assert server.name == "docs"
    assert server.command == "npx"
    assert server.args == ["-y", "@modelcontextprotocol/server-docs"]
    assert server.env == {"DOCS_API_KEY": "local-token"}
    assert server.allowed_tools == ["search", "fetch_page"]
    assert server.disabled is True
    assert server.timeout == 30


def test_get_mcp_config_returns_empty_config_when_file_missing(tmp_path: Path) -> None:
    repository = JsonMCPConfigRepository(tmp_path)

    mcp_config = repository.get_mcp_config()

    assert mcp_config.servers == []


def test_get_mcp_config_marks_only_source_fields_as_provided(tmp_path: Path) -> None:
    write_mcp_json(tmp_path, {"docs": {"command": "npx"}})
    repository = JsonMCPConfigRepository(tmp_path)

    mcp_config = repository.get_mcp_config()

    server = mcp_config.servers[0]
    provided_fields = server.model_dump(
        exclude={"name"},
        exclude_unset=True,
        exclude_none=True,
    )
    assert set(provided_fields) == {"command"}
