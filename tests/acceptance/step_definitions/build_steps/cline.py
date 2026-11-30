import shutil
from pathlib import Path

from pytest_bdd import given, then, when

from infrastructure.repositories import MarkdownRulesRepository, YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.support.context import ScenarioState
from tests.acceptance.support.expectations import build_cline_agent_body


@given("сборщик настроен на Cline")
def set_cline_builder() -> None:
    settings.builder = "Cline"


@given("сгенерированные файлы конфигурации Cline отсутствуют")
def cline_outputs_absent(workspace: Path) -> None:
    shutil.rmtree(workspace / ".cline", ignore_errors=True)
    (workspace / ".clineignore").unlink(missing_ok=True)


@when("сборка конфигурации Cline выполнена")
def build_cline_executed(build_client, scenario_state: ScenarioState) -> None:
    scenario_state.command_output = build_client.run()


@then("каталог .cline/agents содержит один файл агента для каждой роли из roles.yaml")
def cline_agents_have_file_per_role(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    generated_names = {
        path.stem for path in (workspace / ".cline" / "agents").glob("*.md")
    }
    expected_names = {role.slug for role in roles}
    assert generated_names == expected_names


@then("каждый файл агента Cline называется по slug соответствующей роли")
def cline_agent_filenames_follow_slugs(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    agents_dir = workspace / ".cline" / "agents"
    for role in roles:
        agent_path = agents_dir / f"{role.slug}.md"
        assert agent_path.is_file(), f"{role.slug}: missing agent file {agent_path.name}"


@then("каждый файл агента Cline содержит frontmatter с полями name и description")
def cline_agents_have_metadata(workspace: Path, cline_agent_config_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    for role in roles:
        metadata = cline_agent_config_file_client.read_metadata(
            workspace / ".cline" / "agents" / f"{role.slug}.md"
        )
        assert "name" in metadata, f"{role.slug}: frontmatter has no name field"
        assert "description" in metadata, f"{role.slug}: frontmatter has no description field"


@then("значение поля name каждого агента Cline соответствует slug роли")
def cline_agents_have_slug_names(
    workspace: Path, cline_agent_config_file_client
) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    for role in roles:
        agent = cline_agent_config_file_client.read(
            workspace / ".cline" / "agents" / f"{role.slug}.md"
        )
        assert agent["name"] == role.slug


@then("значение поля description каждого агента Cline соответствует описанию роли")
def cline_agents_have_descriptions(
    workspace: Path, cline_agent_config_file_client
) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    for role in roles:
        agent = cline_agent_config_file_client.read(
            workspace / ".cline" / "agents" / f"{role.slug}.md"
        )
        assert agent["description"] == role.description


@then(
    "для каждой роли тело файла агента Cline содержит определение роли, "
    "условия применения и пользовательские инструкции, разделённые пустыми строками"
)
def cline_agents_have_body(workspace: Path, cline_agent_config_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    for role in roles:
        agent = cline_agent_config_file_client.read(
            workspace / ".cline" / "agents" / f"{role.slug}.md"
        )
        assert agent["body"] == build_cline_agent_body(role)


@then("каталог .cline/rules содержит только файлы правил из каталога конфигурации агентов")
def cline_rules_dir_matches(workspace: Path) -> None:
    rules = MarkdownRulesRepository(settings.agents_dir).get_rules()
    generated_names = {path.name for path in (workspace / ".cline" / "rules").glob("*")}
    expected_names = {rule.filename for rule in rules}
    assert generated_names == expected_names


@then("вывод команды сообщает об успешной сборке конфигурации Cline")
def cline_success_reported(scenario_state: ScenarioState) -> None:
    assert "Built Cline config" in scenario_state.command_output
