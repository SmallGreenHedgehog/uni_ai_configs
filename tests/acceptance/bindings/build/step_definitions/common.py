from pathlib import Path

from pytest_bdd import given, parsers, then

from infrastructure.settings import settings


@given("исходная конфигурация агентов существует в каталоге конфигурации агентов")
def source_config_exists(
    default_roles,
    default_rules,
    default_ignore_entries,
    yaml_file_client,
    markdown_file_client,
    ignore_file_client,
) -> None:
    agents_dir = settings.agents_dir
    roles_data = {"roles": [role.model_dump(by_alias=True) for role in default_roles]}
    yaml_file_client.write(agents_dir / "roles.yaml", roles_data)
    for rule in default_rules:
        markdown_file_client.write(agents_dir / "rules" / rule.filename, rule.content)
    ignore_patterns = [entry.pattern for entry in default_ignore_entries]
    ignore_file_client.write(agents_dir / "ignore", ignore_patterns)


@then(parsers.parse("файл конфигурации существует по пути {path}"))
def config_file_exists(workspace: Path, path: str) -> None:
    assert (workspace / path).exists()


@then(parsers.parse("файл существует по пути {path}"))
def file_exists(workspace: Path, path: str) -> None:
    assert (workspace / path).exists()


@then(parsers.parse("каталог существует по пути {path}"))
def directory_exists(workspace: Path, path: str) -> None:
    assert (workspace / path).is_dir()
