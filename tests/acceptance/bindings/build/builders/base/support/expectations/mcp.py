from typing import Any

from tests.acceptance.bindings.common.support.mcp_source import McpServer


def build_source_server_names(servers: list[McpServer]) -> list[str]:
    names = sorted(server.name for server in servers)
    return names


def build_source_field_values(servers: list[McpServer], source_field: str) -> dict[str, Any]:
    attribute_by_source_field = {
        "command": "command",
        "args": "args",
        "env": "env",
        "alwaysAllow": "always_allow",
        "disabled": "disabled",
        "timeout": "timeout",
    }
    attribute = attribute_by_source_field[source_field]
    values = {server.name: getattr(server, attribute) for server in servers}
    return values


def extract_disabled_server_names(servers: list[McpServer]) -> list[str]:
    names = [server.name for server in servers if server.disabled]
    return names


def find_missing_server_names(servers: dict[str, dict], expected_names: list[str]) -> list[str]:
    missing_names = [name for name in expected_names if name not in servers]
    return missing_names


def find_mismatched_server_fields(
    servers: dict[str, dict],
    expected_values: dict[str, Any],
    field: str,
) -> list[str]:
    mismatched_names = [
        name
        for name, expected_value in expected_values.items()
        if servers.get(name, {}).get(field) != expected_value
    ]
    return mismatched_names


def find_servers_with_field(servers: dict[str, dict], field: str) -> list[str]:
    names = [name for name, entry in servers.items() if field in entry]
    return names
