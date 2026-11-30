import shutil
from pathlib import Path

from pytest_bdd import given, then, when

from infrastructure.repositories import MarkdownRulesRepository, YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.support.context import ScenarioState
from tests.acceptance.support.expectations import build_cline_skill_body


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
    generated_slugs = {path.name for path in skills_dir.iterdir() if path.is_dir()}
    expected_slugs = {role.slug for role in roles}
    assert generated_slugs == expected_slugs


@then("каждый каталог навыка Cline называется по slug соответствующей роли")
def cline_skill_directories_follow_slugs(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for role in roles:
        skill_dir = skills_dir / role.slug
        assert skill_dir.is_dir(), f"{role.slug}: missing skill directory {skill_dir.name}"


@then("каждый каталог навыка Cline содержит файл навыка SKILL.md")
def cline_skill_directories_have_skill_file(workspace: Path) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for role in roles:
        skill_path = skills_dir / role.slug / "SKILL.md"
        assert skill_path.is_file(), f"{role.slug}: missing skill file {skill_path.name}"


@then("каждый файл навыка Cline содержит frontmatter с полями name и description")
def cline_skills_have_metadata(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for role in roles:
        metadata = cline_skill_file_client.read_metadata(
            skills_dir / role.slug / "SKILL.md"
        )
        assert "name" in metadata, f"{role.slug}: frontmatter has no name field"
        assert "description" in metadata, f"{role.slug}: frontmatter has no description field"


@then("значение поля name каждого навыка Cline соответствует slug роли")
def cline_skills_have_slug_names(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for role in roles:
        skill = cline_skill_file_client.read(skills_dir / role.slug / "SKILL.md")
        assert skill["name"] == role.slug


@then("значение поля description каждого навыка Cline соответствует описанию роли")
def cline_skills_have_descriptions(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for role in roles:
        skill = cline_skill_file_client.read(skills_dir / role.slug / "SKILL.md")
        assert skill["description"] == role.description


@then(
    "для каждой роли тело файла навыка Cline содержит определение роли, "
    "условия применения и пользовательские инструкции, разделённые пустыми строками"
)
def cline_skills_have_body(workspace: Path, cline_skill_file_client) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    skills_dir = workspace / ".cline" / "skills"
    for role in roles:
        skill = cline_skill_file_client.read(skills_dir / role.slug / "SKILL.md")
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
