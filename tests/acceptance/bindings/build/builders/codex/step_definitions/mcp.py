from pathlib import Path

from pytest_bdd import given, parsers, then

from infrastructure.repositories import YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.bindings.build.builders.base.support.expectations.mcp import (
    build_source_field_values,
    build_source_server_names,
    extract_disabled_server_names,
    find_mismatched_server_fields,
    find_missing_server_names,
)
from tests.acceptance.bindings.build.builders.codex.support.expectations.mcp import (
    build_codex_agent_sections,
)
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.clients import McpFileClient
from tests.acceptance.bindings.common.support.mcp_source import read_source_mcp_servers


@given("файл .codex/config.toml уже содержит секции agents.<slug>")
def codex_config_contains_agents(workspace: Path, codex_config_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    sections = build_codex_agent_sections(roles)
    agents = [
        {
            "slug": slug,
            "description": section["description"],
            "prompt": section["prompt"],
        }
        for slug, section in sections.items()
    ]
    codex_config_file_client.write(workspace / ".codex" / "config.toml", agents)


@then(parsers.parse("файл {path} содержит секцию mcp_servers.<имя> для каждого исходного MCP-сервера"))
def codex_config_file_contains_mcp_sections(
    path: str,
    workspace: Path,
    mcp_file_client: McpFileClient,
) -> None:
    codex_contains_mcp_sections(workspace, mcp_file_client)


@then("файл содержит секцию mcp_servers.<имя> для каждого исходного MCP-сервера")
def codex_contains_mcp_sections(
    workspace: Path,
    mcp_file_client: McpFileClient,
) -> None:
    agent_settings = get_agent_settings(settings.builder)
    servers = agent_settings.read_mcp_servers(workspace)
    source_servers = read_source_mcp_servers(settings.agents_dir, mcp_file_client)
    expected_names = build_source_server_names(source_servers)
    missing_names = find_missing_server_names(servers, expected_names)
    assert missing_names == []


@then(parsers.parse("каждая секция mcp_servers.<имя> содержит поле {field}, равное исходному {source_field}"))
def codex_mcp_section_field_matches(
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


@then("каждая секция mcp_servers.<имя> содержит поле enabled, равное false для отключённого исходного сервера")
def codex_mcp_disabled_servers_are_disabled(
    workspace: Path,
    mcp_file_client: McpFileClient,
) -> None:
    source_servers = read_source_mcp_servers(settings.agents_dir, mcp_file_client)
    disabled_names = extract_disabled_server_names(source_servers)
    agent_settings = get_agent_settings(settings.builder)
    servers = agent_settings.read_mcp_servers(workspace)
    expected_values = {name: False for name in disabled_names}
    mismatched_names = find_mismatched_server_fields(servers, expected_values, "enabled")
    assert mismatched_names == []


@then("секции mcp_servers в файле .codex/config.toml отсутствуют")
def codex_mcp_sections_absent(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    servers = agent_settings.read_mcp_servers(workspace)
    assert servers == {}


@then("секции agents.<slug> файла .codex/config.toml сохранены без изменений")
def codex_agents_sections_preserved(workspace: Path, codex_config_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    expected_sections = build_codex_agent_sections(roles)
    agents = codex_config_file_client.read(workspace / ".codex" / "config.toml")
    actual_sections = {
        agent["slug"]: {
            "description": agent["description"],
            "prompt": agent["prompt"],
        }
        for agent in agents
    }
    assert actual_sections == expected_sections
