from pathlib import Path

from pytest_bdd import then

from infrastructure.repositories import MarkdownRulesRepository, YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.bindings.build.builders.base.support.expectations.rules import (
    combine_role_specific_contents,
    extract_rule_filenames,
    find_mismatched_filenames,
    find_missing_filenames,
    find_present_contents,
    find_role_slugs_with_filename,
    find_roles_without_role_specific_rules,
    find_rule_by_filename,
)
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.context import ScenarioState
from tests.acceptance.bindings.common.support.rules_source import (
    read_directory_files,
    read_general_rules,
    read_role_specific_rules,
)


@then("каталог .roo/rules содержит только файлы правил из каталога конфигурации агентов")
def roomodes_rules_dir_matches(workspace: Path) -> None:
    rules = MarkdownRulesRepository(settings.agents_dir).get_rules()
    generated_names = {path.name for path in (workspace / ".roo" / "rules").glob("*")}
    expected_names = {rule.filename for rule in rules}
    assert generated_names == expected_names


@then("каталог .roo/rules содержит все общие правила из корня каталога rules")
def zoocode_rules_dir_contains_general_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    assert find_missing_filenames(files, general_rules) == []


@then("каталог .roo/rules не содержит правил уровня роли")
def zoocode_rules_dir_lacks_role_specific_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    text = "\n\n".join(files.values())
    role_contents = combine_role_specific_contents(role_specific_rules)
    assert find_present_contents(text, role_contents) == []


@then("для каждой роли с правилами уровня роли существует каталог .roo/rules-<slug>")
def zoocode_role_specific_rules_dirs_exist(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    missing_slugs = [
        slug
        for slug in role_specific_rules
        if not agent_settings.role_specific_rules_dir(workspace, slug).is_dir()
    ]
    assert missing_slugs == []


@then("каталог .roo/rules-<slug> содержит только файлы правил уровня этой роли")
def zoocode_role_specific_rules_dirs_contain_own_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    for slug, rules_for_role in role_specific_rules.items():
        role_specific_rules_dir = agent_settings.role_specific_rules_dir(workspace, slug)
        files = read_directory_files(role_specific_rules_dir)
        expected_filenames = sorted(extract_rule_filenames(rules_for_role))
        assert sorted(files) == expected_filenames
        assert find_mismatched_filenames(files, rules_for_role) == []


@then("каждый файл правила уровня роли сохраняет исходное имя файла и содержимое")
def zoocode_role_specific_rules_preserve_files(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    for slug, rules_for_role in role_specific_rules.items():
        role_specific_rules_dir = agent_settings.role_specific_rules_dir(workspace, slug)
        files = read_directory_files(role_specific_rules_dir)
        assert find_mismatched_filenames(files, rules_for_role) == []


@then("каталог .roo/rules-<slug> каждой из этих ролей содержит файл с этим именем")
def zoocode_each_role_specific_rules_dir_has_shared_file(
    workspace: Path,
    scenario_state: ScenarioState,
) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    filename = scenario_state.role_specific_rule_filename
    slugs = find_role_slugs_with_filename(role_specific_rules, filename)
    assert slugs
    for slug in slugs:
        files = read_directory_files(agent_settings.role_specific_rules_dir(workspace, slug))
        assert filename in files


@then("содержимое файла в каталоге каждой роли равно содержимому правила уровня этой роли")
def zoocode_role_specific_rules_dirs_keep_own_shared_content(
    workspace: Path,
    scenario_state: ScenarioState,
) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    filename = scenario_state.role_specific_rule_filename
    slugs = find_role_slugs_with_filename(role_specific_rules, filename)
    for slug in slugs:
        rule = find_rule_by_filename(role_specific_rules[slug], filename)
        assert rule is not None
        files = read_directory_files(agent_settings.role_specific_rules_dir(workspace, slug))
        assert files[filename] == rule.content


@then("каталог .roo/rules-<slug> каждой роли не содержит файлов правил уровня других ролей")
def zoocode_role_specific_rules_dirs_lack_foreign_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    for slug in role_specific_rules:
        other_rules = {
            other_slug: rules for other_slug, rules in role_specific_rules.items() if other_slug != slug
        }
        files = read_directory_files(agent_settings.role_specific_rules_dir(workspace, slug))
        text = "\n\n".join(files.values())
        other_contents = combine_role_specific_contents(other_rules)
        assert find_present_contents(text, other_contents) == []


@then("каталог .roo/rules-<slug> для роли без правил уровня роли отсутствует")
def zoocode_role_without_rules_has_no_dir(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_slugs = [role.slug for role in YamlRolesRepository(settings.agents_dir).get_roles()]
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    roles_without_rules = find_roles_without_role_specific_rules(role_slugs, role_specific_rules)
    assert roles_without_rules
    for slug in roles_without_rules:
        assert not agent_settings.role_specific_rules_dir(workspace, slug).exists()


@then("каталог .roo/rules содержит все общие правила")
def zoocode_rules_dir_matches_general_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    assert find_mismatched_filenames(files, general_rules) == []
