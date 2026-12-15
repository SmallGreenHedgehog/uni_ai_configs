from pathlib import Path

from pytest_bdd import then

from infrastructure.repositories import TextIgnoreRepository
from infrastructure.settings import settings
from tests.acceptance.bindings.build.builders.openhands.support.expectations.ignore import (
    extract_openhands_hook_commands,
)


@then(
    "файл .openhands/hooks.json содержит pre_tool_use hook, "
    "запрещающий доступ к игнорируемым путям"
)
def openhands_hooks_have_pre_tool_use(workspace: Path, json_file_client) -> None:
    hooks_data = json_file_client.read(workspace / ".openhands" / "hooks.json")
    pre_tool_use = hooks_data.get("pre_tool_use", [])
    assert pre_tool_use
    commands = extract_openhands_hook_commands(hooks_data)
    assert commands


@then("pre_tool_use hook содержит каждый непустой ignore-шаблон")
def openhands_hooks_contain_ignore_patterns(workspace: Path, json_file_client) -> None:
    entries = TextIgnoreRepository(settings.agents_dir).get_ignore_entries()
    hooks_data = json_file_client.read(workspace / ".openhands" / "hooks.json")
    commands = extract_openhands_hook_commands(hooks_data)
    rendered = "\n".join(commands)
    for entry in entries:
        assert entry.pattern in rendered
