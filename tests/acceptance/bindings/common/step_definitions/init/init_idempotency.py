import shutil
from pathlib import Path

import pytest
from pytest_bdd import given, then, when

from infrastructure.settings import settings
from tests.acceptance.bindings.common.step_definitions.init.init_creation import INIT_FILES
from tests.acceptance.bindings.common.support.context import ScenarioState


@when("инициализация конфигурации агентов выполнена повторно")
def init_executed_again(init_client, scenario_state: ScenarioState) -> None:
    scenario_state.command_output = init_client.run()


@given("в каталоге конфигурации агентов уже существует файл конфигурации roles.yaml")
def existing_roles_file() -> None:
    settings.agents_dir.mkdir(parents=True, exist_ok=True)
    (settings.agents_dir / "roles.yaml").write_text("roles: []\n", encoding="utf-8")


@then("существующий файл конфигурации roles.yaml не перезаписан")
def roles_file_untouched() -> None:
    content = (settings.agents_dir / "roles.yaml").read_text(encoding="utf-8")
    assert content == "roles: []\n"


@then("остальные файлы конфигурации созданы")
def other_init_files_created() -> None:
    for relative_path in [
        "ignore",
        "rules/architecture.md",
        "rules/branches.md",
        "rules/code-style.md",
        "rules/commits.md",
    ]:
        assert (settings.agents_dir / relative_path).exists()


@then("вывод команды сообщает о пропущенных файлах конфигурации")
def report_lists_skipped(scenario_state: ScenarioState) -> None:
    assert "Skipped existing agent configs:" in scenario_state.command_output


@then("вывод команды перечисляет файл конфигурации roles.yaml как пропущенный")
def report_lists_roles_as_skipped(scenario_state: ScenarioState) -> None:
    path = str(settings.agents_dir / "roles.yaml")
    assert path in scenario_state.command_output


@given("инициализация конфигурации агентов уже выполнена")
def init_already_executed(init_client, scenario_state: ScenarioState) -> None:
    init_client.run()
    scenario_state.file_mtimes = {
        relative_path: (settings.agents_dir / relative_path).stat().st_mtime_ns for relative_path in INIT_FILES
    }


@then("ни один файл конфигурации не изменён")
def no_init_file_changed(scenario_state: ScenarioState) -> None:
    for relative_path, recorded_mtime in scenario_state.file_mtimes.items():
        current_mtime = (settings.agents_dir / relative_path).stat().st_mtime_ns
        assert current_mtime == recorded_mtime


@then("вывод команды не сообщает о созданных файлах конфигурации")
def report_has_no_created(scenario_state: ScenarioState) -> None:
    assert "Initialized agent configs:" not in scenario_state.command_output


@given("каталог конфигурации агентов задан настраиваемым путём")
def custom_agents_dir(workspace: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    custom_dir = workspace / "custom" / "agents"
    monkeypatch.setattr(settings, "agents_dir", custom_dir)
    if custom_dir.exists():
        shutil.rmtree(custom_dir)
    custom_dir.mkdir(parents=True)


@then("файлы конфигурации создаются в настраиваемом каталоге конфигурации агентов")
def init_files_in_custom_dir() -> None:
    for relative_path in INIT_FILES:
        assert (settings.agents_dir / relative_path).exists()
