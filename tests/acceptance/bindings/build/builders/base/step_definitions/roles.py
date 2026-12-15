from pathlib import Path

from pytest_bdd import given, parsers, then

from infrastructure.settings import settings
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.factories import RoleFactory


@given(parsers.parse("роль с description {raw}"))
def role_with_description(raw: str, yaml_file_client) -> None:
    role = RoleFactory.build(description=raw)
    roles_data = {"roles": [role.model_dump(by_alias=True)]}
    yaml_file_client.write(settings.agents_dir / "roles.yaml", roles_data)


@given("роль с пустым полем description")
def role_with_empty_description(yaml_file_client) -> None:
    role = RoleFactory.build(description="")
    roles_data = {"roles": [role.model_dump(by_alias=True)]}
    yaml_file_client.write(settings.agents_dir / "roles.yaml", roles_data)


@then(parsers.parse("итоговое поле description равно {rendered}"))
def description_matches_rendered(workspace: Path, rendered: str) -> None:
    agent_settings = get_agent_settings(settings.builder)
    value = agent_settings.rendered_description(workspace)
    assert value == rendered


@then("итоговое поле description является пустой строкой в кавычках")
def description_is_quoted_empty_string(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    value = agent_settings.rendered_description(workspace)
    assert value == '""'
