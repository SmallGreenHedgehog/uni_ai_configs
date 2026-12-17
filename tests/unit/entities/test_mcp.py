import pytest
from pydantic import ValidationError

from entities import MCPConfig, MCPServer


def test_mcp_server_creates_with_name_and_command() -> None:
    server = MCPServer(name="docs", command="npx")

    assert server.name == "docs"
    assert server.command == "npx"


def test_mcp_server_defaults_optional_fields() -> None:
    server = MCPServer(name="docs", command="npx")

    assert server.args == []
    assert server.env == {}
    assert server.allowed_tools == []
    assert server.disabled is False
    assert server.timeout is None


def test_mcp_server_rejects_empty_name() -> None:
    with pytest.raises(ValidationError):
        MCPServer(name="", command="npx")


def test_mcp_server_rejects_empty_command() -> None:
    with pytest.raises(ValidationError):
        MCPServer(name="docs", command="")


def test_mcp_config_defaults_to_empty_servers() -> None:
    mcp_config = MCPConfig()

    assert mcp_config.servers == []
