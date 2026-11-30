import shutil
from pathlib import Path

from pytest_bdd import given, then, when

from infrastructure.repositories import MarkdownRulesRepository, YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.support.context import ScenarioState
from tests.acceptance.support.expectations import (
    build_cline_skill_body,
    build_cline_skill_name,
)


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


@then("каталог .cline/skills содержит один навык для каждой роли из roles.yaml")
def cline_skills_have_directory_per_role(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    generated_names = {path.name for path in skills_dir.iterdir() if path.is_dir()}
    expected_names = {
        build_cline_skill_name(role, index) for index, role in enumerate(roles, start=1)
    }
    assert generated_names == expected_names


@then("каждый каталог навыка Cline называется по номеру и slug соответствующей роли")
def cline_skill_directories_follow_names(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for index, role in enumerate(roles, start=1):
        skill_name = build_cline_skill_name(role, index)
        skill_dir = skills_dir / skill_name
        assert skill_dir.is_dir(), f"{skill_name}: missing skill directory {skill_dir.name}"


@then("каталоги навыков Cline пронумерованы в том же порядке, что и роли из roles.yaml")
def cline_skills_follow_role_order(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    generated_names = sorted(path.name for path in skills_dir.iterdir() if path.is_dir())
    expected_names = [
        build_cline_skill_name(role, index) for index, role in enumerate(roles, start=1)
    ]
    assert generated_names == expected_names


@then("каждый каталог навыка Cline содержит файл навыка SKILL.md")
def cline_skill_directories_have_skill_file(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for index, role in enumerate(roles, start=1):
        skill_name = build_cline_skill_name(role, index)
        skill_path = skills_dir / skill_name / "SKILL.md"
        assert skill_path.is_file(), f"{skill_name}: missing skill file {skill_path.name}"


@then("каждый файл навыка Cline содержит frontmatter с полями name и description")
def cline_skills_have_metadata(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for index, role in enumerate(roles, start=1):
        skill_name = build_cline_skill_name(role, index)
        metadata = cline_skill_file_client.read_metadata(
            skills_dir / skill_name / "SKILL.md"
        )
        assert "name" in metadata, f"{skill_name}: frontmatter has no name field"
        assert "description" in metadata, f"{skill_name}: frontmatter has no description field"


@then("значение поля name каждого навыка Cline соответствует номеру и slug роли")
def cline_skills_have_numbered_names(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for index, role in enumerate(roles, start=1):
        skill_name = build_cline_skill_name(role, index)
        skill = cline_skill_file_client.read(skills_dir / skill_name / "SKILL.md")
        assert skill["name"] == skill_name


@then("значение поля description каждого навыка Cline соответствует описанию роли")
def cline_skills_have_descriptions(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for index, role in enumerate(roles, start=1):
        skill_name = build_cline_skill_name(role, index)
        skill = cline_skill_file_client.read(skills_dir / skill_name / "SKILL.md")
        assert skill["description"] == role.description


@then(
    "для каждой роли тело файла навыка Cline содержит определение роли, "
    "условия применения и пользовательские инструкции, разделённые пустыми строками"
)
def cline_skills_have_body(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for index, role in enumerate(roles, start=1):
        skill_name = build_cline_skill_name(role, index)
        skill = cline_skill_file_client.read(skills_dir / skill_name / "SKILL.md")
        assert skill["body"] == build_cline_skill_body(role)


@then("каталог .cline/rules содержит только файлы правил из каталога конфигурации агентов")
def cline_rules_dir_matches(workspace: Path) -> None:
    rules = MarkdownRulesRepository(settings.agents_dir).get_rules()
    generated_names = {path.name for path in (workspace / ".cline" / "rules").glob("*")}
    expected_names = {rule.filename for rule in rules}
    assert generated_names == expected_names


@then("вывод команды сообщает об успешной сборке конфигурации Cline")
def cline_success_reported(scenario_state: ScenarioState) -> None:
    assert "Built Cline config" in scenario_state.command_output
