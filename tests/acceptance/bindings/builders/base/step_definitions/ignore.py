from pathlib import Path

from pytest_bdd import then

from infrastructure.repositories import TextIgnoreRepository
from infrastructure.settings import settings
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings


@then("файл содержит каждый непустой ignore-шаблон на отдельной строке")
def ignore_file_has_patterns(workspace: Path, ignore_file_client) -> None:
    entries = TextIgnoreRepository(settings.agents_dir).get_ignore_entries()
    agent_settings = get_agent_settings(settings.builder)
    path = agent_settings.ignore_file_path(workspace)
    lines = ignore_file_client.read(path)
    assert lines == [entry.pattern for entry in entries]
