from pathlib import Path

from pytest_bdd import given, parsers, then


@given("исходная конфигурация агентов существует в каталоге конфигурации агентов")
def source_config_exists(source_config_dir: Path) -> None:
    roles = source_config_dir / "roles.yaml"
    assert roles.is_file()


@then(parsers.parse("файл конфигурации существует по пути {path}"))
def config_file_exists(workspace: Path, path: str) -> None:
    assert (workspace / path).exists()


@then(parsers.parse("файл существует по пути {path}"))
def file_exists(workspace: Path, path: str) -> None:
    assert (workspace / path).exists()


@then(parsers.parse("каталог существует по пути {path}"))
def directory_exists(workspace: Path, path: str) -> None:
    assert (workspace / path).is_dir()
