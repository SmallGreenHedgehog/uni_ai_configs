import contextlib
import io
from abc import ABC, abstractmethod

from cli.commands.build import BuildCommand
from cli.commands.init import InitCommand
from infrastructure.settings import settings


class CliClient(ABC):
    def run(self) -> str:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self._execute_command()
        result = output.getvalue()
        return result

    @abstractmethod
    def _execute_command(self) -> None:
        raise NotImplementedError


class BuildClient(CliClient):
    def __init__(self, role_specific_rules_merge_mode: str | None = None) -> None:
        self.__role_specific_rules_merge_mode = role_specific_rules_merge_mode

    def _execute_command(self) -> None:
        mode = self.__role_specific_rules_merge_mode
        if mode is None:
            self.__execute_default_build()
        else:
            self.__execute_build_with_mode(mode)

    @staticmethod
    def __execute_default_build() -> None:
        command = BuildCommand()
        command.run()

    @staticmethod
    def __execute_build_with_mode(mode: str) -> None:
        previous_mode = settings.role_specific_rules_merge_mode
        settings.role_specific_rules_merge_mode = mode
        try:
            command = BuildCommand()
            command.run()
        finally:
            settings.role_specific_rules_merge_mode = previous_mode


class InitClient(CliClient):
    def _execute_command(self) -> None:
        InitCommand().run()
