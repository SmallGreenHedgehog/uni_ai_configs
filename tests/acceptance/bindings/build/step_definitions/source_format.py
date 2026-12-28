from collections.abc import Callable
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path

from pytest_bdd import given, parsers, then, when

from entities import Rule
from infrastructure.settings import settings
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.clients import (
    BuildClient,
    MarkdownFileClient,
    McpFileClient,
    YamlFileClient,
)
from tests.acceptance.bindings.common.support.clients.source_config import read_build_files, write_control_files
from tests.acceptance.bindings.common.support.clients.source_format import (
    ControlRulesRepository,
    register_control_format,
)
from tests.acceptance.bindings.common.support.context import ScenarioState
from tests.acceptance.bindings.common.support.mcp_source import McpServer, write_source_mcp_servers
from tests.acceptance.bindings.common.support.role_specific_rules import resolve_builder_name
from tests.acceptance.bindings.common.support.rules_source import write_role_specific_rules
from tests.acceptance.bindings.common.support.skills_source import Skill, write_source_skills


@given(
    'исходная конфигурация в формате "uni-zoo-role-dirs" содержит роли, общие правила, '
    "правила уровня роли, исключения, навыки и серверы MCP"
)
def prepare_complete_source(
    source_config_dir: Path,
    default_role_specific_rules: dict[str, list[Rule]],
    default_skills: list[Skill],
    default_mcp_servers: list[McpServer],
    markdown_file_client: MarkdownFileClient,
    mcp_file_client: McpFileClient,
) -> None:
    write_role_specific_rules(source_config_dir, default_role_specific_rules)
    write_source_skills(source_config_dir, default_skills, markdown_file_client)
    write_source_mcp_servers(source_config_dir, default_mcp_servers, mcp_file_client)


@given("настройка UNI_SOURCE_FORMAT не задана")
def omit_source_format(build_root: Path, select_source_format: Callable[[Path, str | None], None]) -> None:
    select_source_format(build_root, None)


@given(
    parsers.parse(
        "эта конфигурация успешно собрана для {builder} без настройки UNI_SOURCE_FORMAT в отдельном пустом каталоге"
    )
)
@given(
    parsers.parse(
        'эта конфигурация успешно собрана для {builder} с UNI_SOURCE_FORMAT="{source_format}" '
        "в отдельном пустом каталоге"
    )
)
def build_first_config(
    builder: str,
    first_build_root: Path,
    select_source_format: Callable[[Path, str | None], None],
    build_client: BuildClient,
    source_format: str | None = None,
) -> None:
    assert settings.builder == resolve_builder_name(builder)
    select_source_format(first_build_root, source_format)
    build_client.run()
    assert read_build_files(first_build_root)


@given(
    parsers.parse("часть выходных файлов {builder} содержит контрольные данные, а остальные файлы отсутствуют"),
    target_fixture="outputs_before_build",
)
def prepare_existing_outputs(
    builder: str, build_root: Path, default_skills: list[Skill]
) -> tuple[set[Path], dict[str, bytes]]:
    agent = get_agent_settings(resolve_builder_name(builder))
    write_control_files(build_root, agent, default_skills[0].name)
    outputs = set(build_root.rglob("*")), read_build_files(build_root)
    return outputs


@given(parsers.parse('только в тестах доступен формат "{name}" с другим текстом одного из общих правил'))
def add_test_format(name: str, build_root: Path, yaml_file_client: YamlFileClient) -> None:
    register_control_format(build_root, name, yaml_file_client)


@when(parsers.parse('сборка конфигурации {builder} запущена с UNI_SOURCE_FORMAT="{source_format}"'))
@when(
    parsers.parse(
        'сборка конфигурации {builder} выполнена в другом пустом каталоге с UNI_SOURCE_FORMAT="{source_format}"'
    )
)
@when(
    parsers.parse(
        'сборка той же конфигурации {builder} выполнена в другом пустом каталоге с UNI_SOURCE_FORMAT="{source_format}"'
    )
)
def build_with_source_format(
    builder: str,
    source_format: str,
    build_root: Path,
    select_source_format: Callable[[Path, str | None], None],
    build_client: BuildClient,
    scenario_state: ScenarioState,
) -> None:
    assert settings.builder == resolve_builder_name(builder)
    stderr = StringIO()
    with redirect_stderr(stderr):
        try:
            select_source_format(build_root, source_format)
            scenario_state.command_output = build_client.run()
        except SystemExit as error:
            scenario_state.exit_code = error.code if isinstance(error.code, int) else int(error.code is not None)
            if isinstance(error.code, str):
                stderr.write(error.code)
        else:
            scenario_state.exit_code = 0
    scenario_state.command_error = stderr.getvalue()


@then("код завершения сборки равен нулю")
def check_success(scenario_state: ScenarioState) -> None:
    assert scenario_state.exit_code == 0, scenario_state.command_error


@then(
    parsers.parse(
        "результаты сборки ролей, правил, исключений, навыков и MCP совпадают по относительным путям и байтам "
        "с эталоном прежней сборки {builder} для этих данных"
    )
)
def compare_with_previous_build(
    builder: str, build_root: Path, previous_build_files: dict[str, bytes], scenario_state: ScenarioState
) -> None:
    assert settings.builder == resolve_builder_name(builder)
    assert read_build_files(build_root) == previous_build_files
    assert scenario_state.loaded_source_format == "uni-zoo-role-dirs"


@then("наборы относительных путей всех выходных файлов обеих сборок совпадают")
def compare_paths(first_build_root: Path, build_root: Path) -> None:
    original = read_build_files(first_build_root)
    assert read_build_files(build_root).keys() == original.keys()


@then("файлы по каждому пути побайтово совпадают")
def compare_files(first_build_root: Path, build_root: Path, scenario_state: ScenarioState) -> None:
    assert read_build_files(build_root) == read_build_files(first_build_root)
    assert scenario_state.loaded_source_format == "uni-zoo-role-dirs"


@then("код завершения сборки отличен от нуля")
def check_failure(scenario_state: ScenarioState) -> None:
    assert scenario_state.exit_code not in (None, 0), "Build accepted an unknown UNI_SOURCE_FORMAT"


@then(
    parsers.parse(
        'сообщение об ошибке указывает неизвестное значение "{unknown}" настройки UNI_SOURCE_FORMAT '
        'и допустимый формат "{allowed}"'
    )
)
def check_diagnostic(unknown: str, allowed: str, scenario_state: ScenarioState) -> None:
    assert "UNI_SOURCE_FORMAT" in scenario_state.command_error
    assert unknown in scenario_state.command_error
    assert allowed in scenario_state.command_error


@then("новые выходные файлы и каталоги не созданы")
def check_no_new_outputs(build_root: Path, outputs_before_build: tuple[set[Path], dict[str, bytes]]) -> None:
    existing_paths, _ = outputs_before_build
    assert not set(build_root.rglob("*")).difference(existing_paths)


@then("все существовавшие выходные файлы сохранены по прежним путям без изменения байтов")
def check_existing_outputs(build_root: Path, outputs_before_build: tuple[set[Path], dict[str, bytes]]) -> None:
    _, existing_files = outputs_before_build
    assert read_build_files(build_root) == existing_files


@then(
    parsers.parse("в {location} исходный текст контрольного правила заменён текстом из тестового формата"),
    target_fixture="control_rule_path",
)
def check_control_rule(
    location: str, first_build_root: Path, build_root: Path, default_rules: list[Rule], scenario_state: ScenarioState
) -> str:
    control = default_rules[0]
    path = Path(location)
    if (first_build_root / path).is_dir():
        path /= control.filename
    previous = (first_build_root / path).read_bytes()
    original = control.content.rstrip().encode()
    replacement = ControlRulesRepository.replacement.rstrip().encode()
    assert previous.count(original) == 1
    assert (build_root / path).read_bytes() == previous.replace(original, replacement)
    assert scenario_state.loaded_source_format == "test-control-rule"
    relative_path = path.as_posix()
    return relative_path


@then("других отличий в правилах нет")
@then("относительные пути и байты всех файлов ролей, исключений, навыков и MCP совпадают с первой сборкой")
def compare_unchanged_files(first_build_root: Path, build_root: Path, control_rule_path: str) -> None:
    first = read_build_files(first_build_root)
    second = read_build_files(build_root)
    assert first.keys() == second.keys()
    assert {path for path in first if first[path] != second[path]} == {control_rule_path}
