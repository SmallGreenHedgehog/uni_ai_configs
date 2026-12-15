from pathlib import Path

from pytest_bdd import then

from infrastructure.repositories import YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.bindings.build.builders.claude_agent.support.expectations.roles import (
    build_claude_agent_body,
    build_claude_agent_name,
)


@then("каталог содержит один файл агента для каждой роли из roles.yaml")
def claude_agents_have_file_per_role(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    generated_names = {path.stem for path in (workspace / ".claude" / "agents").glob("*.md")}
    expected_names = {build_claude_agent_name(role, index) for index, role in enumerate(roles, start=1)}
    assert generated_names == expected_names


@then("файлы агентов пронумерованы в том же порядке, что и роли из roles.yaml")
def claude_agents_follow_role_order(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    generated_names = sorted(path.stem for path in (workspace / ".claude" / "agents").glob("*.md"))
    expected_names = [build_claude_agent_name(role, index) for index, role in enumerate(roles, start=1)]
    assert generated_names == expected_names


@then("каждый файл агента содержит соответствующие поля name и description")
def claude_agents_have_metadata(workspace: Path, claude_agent_config_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    for index, role in enumerate(roles, start=1):
        agent_name = build_claude_agent_name(role, index)
        agent = claude_agent_config_file_client.read(workspace / ".claude" / "agents" / f"{agent_name}.md")
        assert agent["name"] == agent_name
        assert agent["description"] == role.description


@then(
    "для каждой роли тело файла агента содержит определение роли, условия применения и "
    "пользовательские инструкции, разделённые пустыми строками"
)
def claude_agents_have_body(workspace: Path, claude_agent_config_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    for index, role in enumerate(roles, start=1):
        agent_name = build_claude_agent_name(role, index)
        agent = claude_agent_config_file_client.read(workspace / ".claude" / "agents" / f"{agent_name}.md")
        assert agent["body"] == build_claude_agent_body(role)
