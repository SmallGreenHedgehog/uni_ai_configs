from abc import abstractmethod
from pathlib import Path

from cli.commands.base.base_command import BaseCommand
from infrastructure.settings import settings


class AgentConfigCommand(BaseCommand):
    def __init__(self) -> None:
        self._root_dir = Path.cwd()
        configured_agents_dir = settings.agents_dir
        if configured_agents_dir.is_absolute():
            agents_dir = configured_agents_dir
        else:
            agents_dir = self._root_dir / configured_agents_dir
        self._agents_dir = agents_dir

    def _execute(self) -> None:
        self._execute_configured()

    @abstractmethod
    def _execute_configured(self) -> None: ...
