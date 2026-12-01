from pathlib import Path

import pytest
from pytest_bdd import given, parsers, then

from entities import Role, Rule
from infrastructure.repositories import YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.support.agent_settings import get_agent_settings
from tests.acceptance.support.context import ScenarioState
from tests.acceptance.support.expectations import (
    build_merged_rules,
    collect_mismatched_files,
    collect_missing_contents,
    collect_missing_filenames,
    collect_present_contents,
    collect_role_specific_contents,
    collect_role_specific_filenames,
    collect_role_specific_rules,
    collect_rule_contents,
    collect_rule_filenames,
    find_role_slugs_with_filename,
    find_role_specific_rules_with_filename,
    find_roles_without_role_specific_rules,
    find_rule_by_filename,
    find_unique_role_specific_rule_filenames,
    render_agents_md,
)
from tests.acceptance.support.role_specific_rules import (
    RoleSpecificRulesMode,
    RoleSpecificRulesOutcome,
    apply_config_mode,
    reset_config_mode,
    resolve_builder_name,
)
from tests.acceptance.support.rules_source import (
    read_directory_files,
    read_general_rules,
    read_role_specific_rules,
    remove_role_specific_rules,
    write_role_specific_rule,
    write_role_specific_rules,
)


@given("конфигурация агентов содержит общие правила и правила уровня роли")
def config_contains_role_specific_rules(
    default_rules: list[Rule],
    default_role_specific_rules: dict[str, list[Rule]],
    scenario_state: ScenarioState,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    general_rules = read_general_rules(settings.agents_dir)
    assert collect_rule_filenames(general_rules) == collect_rule_filenames(default_rules)
    write_role_specific_rules(settings.agents_dir, default_role_specific_rules)
    reset_config_mode(monkeypatch)
    scenario_state.role_specific_rules_merge_mode_build = None


@given("общие правила лежат в корне каталога rules, а правила уровня роли - в rules/role-specific")
def rules_layout_matches_source(
    default_rules: list[Rule],
    default_role_specific_rules: dict[str, list[Rule]],
) -> None:
    general_rules = read_general_rules(settings.agents_dir)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    assert collect_rule_filenames(general_rules) == collect_rule_filenames(default_rules)
    assert collect_role_specific_filenames(role_specific_rules) == collect_role_specific_filenames(
        default_role_specific_rules
    )


@given("правило уровня роли совпадает по имени файла с общим правилом")
def role_specific_rule_reuses_general_filename(
    default_rules: list[Rule],
    default_roles: list[Role],
    scenario_state: ScenarioState,
) -> None:
    general_rule = default_rules[0]
    slug = default_roles[0].slug
    content = f"{slug} role-specific override\n"
    role_specific_rule = Rule(filename=general_rule.filename, content=content)
    write_role_specific_rule(settings.agents_dir, slug, role_specific_rule)
    scenario_state.role_specific_rule_filename = general_rule.filename


@given("активен режим пропуска правил уровня роли")
def skip_mode_is_active(monkeypatch: pytest.MonkeyPatch) -> None:
    apply_config_mode(monkeypatch, RoleSpecificRulesMode.SKIP)


@given(parsers.parse("в конфигурации агентов задан режим {mode}"))
def config_mode_is_set(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    config_mode = RoleSpecificRulesMode.from_feature_name(mode)
    apply_config_mode(monkeypatch, config_mode)


@given(parsers.parse("сборка конфигурации {builder} запускается с режимом {mode}"))
def build_runs_with_mode(builder: str, mode: str, scenario_state: ScenarioState) -> None:
    expected_builder = resolve_builder_name(builder)
    assert settings.builder == expected_builder
    build_mode = RoleSpecificRulesMode.from_feature_name(mode)
    scenario_state.role_specific_rules_merge_mode_build = build_mode.value


@given("режим обработки правил уровня роли не задан ни в конфигурации агентов, ни при сборке")
def mode_is_not_set(monkeypatch: pytest.MonkeyPatch, scenario_state: ScenarioState) -> None:
    applied_default = reset_config_mode(monkeypatch)
    scenario_state.role_specific_rules_merge_mode_build = None
    assert applied_default is None or settings.role_specific_rules_merge_mode == applied_default


@given("две роли имеют правила уровня роли с одинаковым именем файла")
def two_roles_share_rule_filename(default_roles: list[Role], scenario_state: ScenarioState) -> None:
    filename = "shared.md"
    for role in default_roles:
        content = f"{role.slug} shared rule\n"
        role_specific_rule = Rule(filename=filename, content=content)
        write_role_specific_rule(settings.agents_dir, role.slug, role_specific_rule)
    scenario_state.role_specific_rule_filename = filename


@given("одна из ролей не имеет правил уровня роли")
def one_role_has_no_role_specific_rules(default_roles: list[Role]) -> None:
    slug = default_roles[0].slug
    remove_role_specific_rules(settings.agents_dir, slug)


@then(parsers.parse("в результате сборки {outcome}"))
def build_result_matches_outcome(outcome: str, workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    text = agent_settings.generated_rules_text(workspace)
    expected_outcome = RoleSpecificRulesOutcome.from_feature_text(outcome)
    general_contents = collect_rule_contents(general_rules)
    role_contents = collect_role_specific_contents(role_specific_rules)
    assert collect_missing_contents(text, general_contents) == []
    if expected_outcome is RoleSpecificRulesOutcome.INCLUDED:
        assert collect_missing_contents(text, role_contents) == []
    else:
        assert collect_present_contents(text, role_contents) == []


@then(parsers.parse("каталог {rules_dir} содержит все общие правила из каталога конфигурации агентов"))
def flat_rules_dir_contains_general_rules(rules_dir: str, workspace: Path) -> None:
    general_rules = read_general_rules(settings.agents_dir)
    files = read_directory_files(workspace / rules_dir)
    assert collect_missing_filenames(files, general_rules) == []


@then("каждый общий файл правила сохраняет исходное имя файла и содержимое")
def flat_rules_dir_preserves_general_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    assert collect_mismatched_files(files, general_rules) == []


@then(parsers.parse("каталог {rules_dir} не содержит подкаталогов"))
def flat_rules_dir_has_no_subdirectories(rules_dir: str, workspace: Path) -> None:
    directory = workspace / rules_dir
    subdirectories = [path.name for path in directory.iterdir() if path.is_dir()]
    assert subdirectories == []


@then(parsers.parse("каталог {rules_dir} содержит общие правила и правила уровня роли"))
def flat_rules_dir_contains_merged_rules(rules_dir: str, workspace: Path) -> None:
    general_rules = read_general_rules(settings.agents_dir)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    merged_rules = build_merged_rules(general_rules, role_specific_rules)
    files = read_directory_files(workspace / rules_dir)
    assert collect_mismatched_files(files, merged_rules) == []


@then(parsers.parse("файлы правил уровня роли лежат в каталоге {rules_dir} без подкаталогов"))
def flat_rules_dir_keeps_role_specific_rules_flat(rules_dir: str, workspace: Path) -> None:
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    all_role_specific_rules = collect_role_specific_rules(role_specific_rules)
    files = read_directory_files(workspace / rules_dir)
    assert collect_missing_filenames(files, all_role_specific_rules) == []


@then("содержимое каждого файла правила уровня роли сохранено без изменений")
def flat_rules_dir_preserves_role_specific_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    all_role_specific_rules = collect_role_specific_rules(role_specific_rules)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    assert collect_mismatched_files(files, all_role_specific_rules) == []


@then("имя файла правила уровня роли сохраняется, если оно не совпадает с именем другого правила")
def flat_rules_dir_keeps_unique_role_specific_rule_filenames(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    unique_filenames = find_unique_role_specific_rule_filenames(general_rules, role_specific_rules)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    missing = [filename for filename in unique_filenames if filename not in files]
    assert missing == []


@then(parsers.parse("каталог {rules_dir} содержит файл с этим именем в единственном экземпляре"))
def flat_rules_dir_has_single_file_with_given_name(
    rules_dir: str,
    workspace: Path,
    scenario_state: ScenarioState,
) -> None:
    filename = scenario_state.role_specific_rule_filename
    path = workspace / rules_dir / filename
    assert path.is_file()
    files = read_directory_files(workspace / rules_dir)
    assert list(files).count(filename) == 1


@then("содержимое этого файла равно содержимому общего правила")
def flat_rules_dir_file_matches_general_rule(workspace: Path, scenario_state: ScenarioState) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    general_rule = find_rule_by_filename(general_rules, scenario_state.role_specific_rule_filename)
    assert general_rule is not None
    files = read_directory_files(agent_settings.rules_dir(workspace))
    assert files[general_rule.filename] == general_rule.content


@then("содержимое правила уровня роли с этим именем не попадает в результат сборки")
def generated_text_lacks_role_specific_rule(workspace: Path, scenario_state: ScenarioState) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    matching_rules = find_role_specific_rules_with_filename(
        role_specific_rules,
        scenario_state.role_specific_rule_filename,
    )
    text = agent_settings.generated_rules_text(workspace)
    role_contents = collect_rule_contents(matching_rules)
    assert collect_present_contents(text, role_contents) == []


@then(parsers.parse("каталог {rules_dir} содержит правила уровня каждой роли"))
def flat_rules_dir_contains_rules_of_every_role(rules_dir: str, workspace: Path) -> None:
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    files = read_directory_files(workspace / rules_dir)
    missing_roles = [
        slug
        for slug, rules_for_role in role_specific_rules.items()
        if collect_mismatched_files(files, rules_for_role)
    ]
    assert missing_roles == []


@then("сборка не создаёт отдельных каталогов правил для ролей")
def build_creates_no_role_specific_rule_directories(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    rules_dir = agent_settings.rules_dir(workspace)
    subdirectories = [path.name for path in rules_dir.iterdir() if path.is_dir()]
    assert subdirectories == []


@then(parsers.parse("каталог {rules_dir} содержит только общие правила"))
def flat_rules_dir_contains_only_general_rules(rules_dir: str, workspace: Path) -> None:
    general_rules = read_general_rules(settings.agents_dir)
    files = read_directory_files(workspace / rules_dir)
    expected_filenames = sorted(collect_rule_filenames(general_rules))
    assert sorted(files) == expected_filenames
    assert collect_mismatched_files(files, general_rules) == []


@then(parsers.parse("файлы правил уровня роли отсутствуют в каталоге {rules_dir}"))
def flat_rules_dir_lacks_role_specific_rules(rules_dir: str, workspace: Path) -> None:
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    files = read_directory_files(workspace / rules_dir)
    text = "\n\n".join(files.values())
    role_contents = collect_role_specific_contents(role_specific_rules)
    assert collect_present_contents(text, role_contents) == []


@then(parsers.parse("каталог {rules_dir} содержит правила уровня роли вместе с общими правилами"))
def flat_rules_dir_contains_general_and_role_specific_rules(rules_dir: str, workspace: Path) -> None:
    general_rules = read_general_rules(settings.agents_dir)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    merged_rules = build_merged_rules(general_rules, role_specific_rules)
    files = read_directory_files(workspace / rules_dir)
    assert collect_mismatched_files(files, merged_rules) == []


@then("файл содержит все общие правила, объединённые пустой строкой, с завершающим переводом строки")
def agents_md_starts_with_general_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    text = agent_settings.generated_rules_text(workspace)
    expected_prefix = render_agents_md(general_rules)
    assert text.startswith(expected_prefix)


@then("файл AGENTS.md содержит общие правила и правила уровня роли")
def agents_md_contains_merged_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    merged_rules = build_merged_rules(general_rules, role_specific_rules)
    text = agent_settings.generated_rules_text(workspace)
    merged_contents = collect_rule_contents(merged_rules)
    assert collect_missing_contents(text, merged_contents) == []


@then("правила уровня роли идут в общем файле без выделения в отдельный подкаталог")
def agents_md_keeps_role_specific_rules_inline(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    text = agent_settings.generated_rules_text(workspace)
    role_contents = collect_role_specific_contents(role_specific_rules)
    assert collect_missing_contents(text, role_contents) == []


@then("файл AGENTS.md содержит содержимое общего правила с этим именем")
def agents_md_contains_general_rule_override(
    workspace: Path,
    scenario_state: ScenarioState,
) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    general_rule = find_rule_by_filename(general_rules, scenario_state.role_specific_rule_filename)
    assert general_rule is not None
    text = agent_settings.generated_rules_text(workspace)
    assert general_rule.content.rstrip() in text


@then("содержимое правила уровня роли с этим именем не попадает в файл AGENTS.md")
def agents_md_lacks_role_specific_rule(workspace: Path, scenario_state: ScenarioState) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    matching_rules = find_role_specific_rules_with_filename(
        role_specific_rules,
        scenario_state.role_specific_rule_filename,
    )
    text = agent_settings.generated_rules_text(workspace)
    role_contents = collect_rule_contents(matching_rules)
    assert collect_present_contents(text, role_contents) == []


@then("файл AGENTS.md содержит правила уровня каждой роли")
def agents_md_contains_rules_of_every_role(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    text = agent_settings.generated_rules_text(workspace)
    role_contents = collect_role_specific_contents(role_specific_rules)
    assert collect_missing_contents(text, role_contents) == []


@then("файл AGENTS.md содержит только общие правила")
def agents_md_contains_only_general_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    text = agent_settings.generated_rules_text(workspace)
    assert text == render_agents_md(general_rules)


@then("содержимое правил уровня роли отсутствует в файле AGENTS.md")
def agents_md_lacks_role_specific_contents(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    text = agent_settings.generated_rules_text(workspace)
    role_contents = collect_role_specific_contents(role_specific_rules)
    assert collect_present_contents(text, role_contents) == []


@then("файл AGENTS.md содержит правила уровня роли вместе с общими правилами")
def agents_md_contains_general_and_role_specific_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    merged_rules = build_merged_rules(general_rules, role_specific_rules)
    text = agent_settings.generated_rules_text(workspace)
    merged_contents = collect_rule_contents(merged_rules)
    assert collect_missing_contents(text, merged_contents) == []


@then("каталог .roo/rules содержит все общие правила из корня каталога rules")
def zoocode_rules_dir_contains_general_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    general_rules = read_general_rules(settings.agents_dir)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    assert collect_missing_filenames(files, general_rules) == []


@then("каталог .roo/rules не содержит правил уровня роли")
def zoocode_rules_dir_lacks_role_specific_rules(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    files = read_directory_files(agent_settings.rules_dir(workspace))
    text = "\n\n".join(files.values())
    role_contents = collect_role_specific_contents(role_specific_rules)
    assert collect_present_contents(text, role_contents) == []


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
        expected_filenames = sorted(collect_rule_filenames(rules_for_role))
        assert sorted(files) == expected_filenames
        assert collect_mismatched_files(files, rules_for_role) == []


@then("каждый файл правила уровня роли сохраняет исходное имя файла и содержимое")
def zoocode_role_specific_rules_preserve_files(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    role_specific_rules = read_role_specific_rules(settings.agents_dir)
    for slug, rules_for_role in role_specific_rules.items():
        role_specific_rules_dir = agent_settings.role_specific_rules_dir(workspace, slug)
        files = read_directory_files(role_specific_rules_dir)
        assert collect_mismatched_files(files, rules_for_role) == []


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
        other_contents = collect_role_specific_contents(other_rules)
        assert collect_present_contents(text, other_contents) == []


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
    assert collect_mismatched_files(files, general_rules) == []
