import shutil
from importlib.resources import files

from pytest_bdd import given, parsers, then, when

from infrastructure.settings import settings
from tests.acceptance.bindings.common.support.context import ScenarioState

INIT_FILES = [
    "roles.yaml",
    "ignore",
    "rules/architecture.md",
    "rules/branches.md",
    "rules/code-style.md",
    "rules/commits.md",
]


@given("каталог конфигурации агентов не содержит файлов конфигурации")
def agents_dir_is_empty() -> None:
    agents_dir = settings.agents_dir
    if agents_dir.exists():
        shutil.rmtree(agents_dir)
    agents_dir.mkdir(parents=True)


@when("инициализация конфигурации агентов выполнена")
def init_executed(init_client, scenario_state: ScenarioState) -> None:
    scenario_state.command_output = init_client.run()


@then(
    "в каталоге конфигурации агентов созданы файлы конфигурации "
    "roles.yaml, ignore, rules/architecture.md, rules/branches.md, rules/code-style.md и rules/commits.md"
)
def all_init_files_created() -> None:
    for relative_path in INIT_FILES:
        assert (settings.agents_dir / relative_path).exists()


@then(parsers.parse("в каталоге конфигурации агентов создан файл конфигурации {relative_path}"))
def init_file_created(relative_path: str) -> None:
    assert (settings.agents_dir / relative_path).exists()


@then(parsers.parse("содержимое файла конфигурации {relative_path} совпадает с содержимым соответствующего шаблона"))
def init_file_matches_template(relative_path: str) -> None:
    generated = (settings.agents_dir / relative_path).read_text(encoding="utf-8")
    resource = files("templates")
    for part in relative_path.split("/"):
        resource = resource / part
    template = resource.read_text(encoding="utf-8")
    assert generated == template


@then("файлы конфигурации правил создаются во вложенном каталоге rules внутри каталога конфигурации агентов")
def rules_are_nested() -> None:
    rules_dir = settings.agents_dir / "rules"
    assert rules_dir.is_dir()
    assert (rules_dir / "architecture.md").exists()
    assert (rules_dir / "branches.md").exists()
    assert (rules_dir / "code-style.md").exists()
    assert (rules_dir / "commits.md").exists()


@then("вывод команды сообщает о созданных файлах конфигурации")
def report_lists_created(scenario_state: ScenarioState) -> None:
    assert "Initialized agent configs:" in scenario_state.command_output


@then("вывод команды перечисляет каждый созданный файл конфигурации")
def report_lists_each_created_file(scenario_state: ScenarioState) -> None:
    for relative_path in INIT_FILES:
        path = str(settings.agents_dir / relative_path)
        assert path in scenario_state.command_output
