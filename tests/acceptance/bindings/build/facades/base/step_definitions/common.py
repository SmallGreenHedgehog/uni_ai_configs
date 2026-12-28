from pathlib import Path

from pytest_bdd import given, parsers, then, when

from infrastructure.settings import settings
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.context import ScenarioState
from tests.acceptance.bindings.common.support.role_specific_rules import resolve_builder_name


@given(parsers.parse("сборщик настроен на {builder}"))
def set_builder(builder: str) -> None:
    settings.builder = resolve_builder_name(builder)


@given(parsers.parse("сгенерированные файлы конфигурации {builder} отсутствуют"))
def outputs_absent(builder: str, workspace: Path) -> None:
    get_agent_settings(resolve_builder_name(builder)).remove_outputs(workspace)


@when(parsers.parse("сборка конфигурации {builder} выполнена"))
def build_executed(builder: str, build_client, scenario_state: ScenarioState) -> None:
    scenario_state.command_output = build_client.run()
    scenario_state.exit_code = 0


@then(parsers.parse("вывод команды сообщает об успешной сборке конфигурации {builder}"))
def success_reported(builder: str, scenario_state: ScenarioState) -> None:
    assert f"Built {builder} config" in scenario_state.command_output
