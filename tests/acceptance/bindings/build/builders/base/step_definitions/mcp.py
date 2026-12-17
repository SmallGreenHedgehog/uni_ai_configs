from pathlib import Path

from pytest_bdd import given, parsers, then

from infrastructure.settings import settings
from tests.acceptance.bindings.build.builders.base.support.expectations.mcp import (
    build_source_field_values,
    build_source_server_names,
    find_mismatched_server_fields,
    find_missing_server_names,
    find_servers_with_field,
)
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.clients import McpFileClient
from tests.acceptance.bindings.common.support.mcp_source import (
    McpServer,
    read_source_mcp_servers,
    remove_source_mcp_servers,
    write_source_mcp_servers,
)


@given("исходная конфигурация агентов содержит MCP-серверы")
def source_config_contains_mcp_servers(
    default_mcp_servers: list[McpServer],
    mcp_file_client: McpFileClient,
) -> None:
    write_source_mcp_servers(settings.agents_dir, default_mcp_servers, mcp_file_client)


@given("исходная конфигурация агентов не содержит MCP-серверов")
def source_config_lacks_mcp_servers() -> None:
    remove_source_mcp_servers(settings.agents_dir)


@then(parsers.parse("секция mcpServers файла {path} содержит запись для каждого исходного MCP-сервера"))
def mcp_section_contains_source_servers(
    path: str,
    workspace: Path,
    mcp_file_client: McpFileClient,
) -> None:
    servers = mcp_file_client.read_servers(workspace / path)
    source_servers = read_source_mcp_servers(settings.agents_dir, mcp_file_client)
    expected_names = build_source_server_names(source_servers)
    missing_names = find_missing_server_names(servers, expected_names)
    assert missing_names == []


@then(parsers.parse("для каждого исходного MCP-сервера поле {field} равно исходному {source_field}"))
def source_mcp_field_matches(
    field: str,
    source_field: str,
    workspace: Path,
    mcp_file_client: McpFileClient,
) -> None:
    source_servers = read_source_mcp_servers(settings.agents_dir, mcp_file_client)
    expected_values = build_source_field_values(source_servers, source_field)
    agent_settings = get_agent_settings(settings.builder)
    servers = agent_settings.read_mcp_servers(workspace)
    mismatched_names = find_mismatched_server_fields(servers, expected_values, field)
    assert mismatched_names == []


@then(parsers.parse("запись каждого MCP-сервера в файле {path} не содержит поле {field}"))
def source_mcp_entries_lack_field(
    path: str,
    field: str,
    workspace: Path,
    mcp_file_client: McpFileClient,
) -> None:
    servers = mcp_file_client.read_servers(workspace / path)
    names_with_field = find_servers_with_field(servers, field)
    assert names_with_field == []


@then(parsers.parse("файл {path} отсутствует"))
def mcp_file_absent(path: str, workspace: Path) -> None:
    assert not (workspace / path).exists()
