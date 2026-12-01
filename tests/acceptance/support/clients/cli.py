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
    def __init__(self, role_rules_fallback: str | None = None) -> None:
        self.__role_rules_fallback = role_rules_fallback

    def _execute_command(self) -> None:
        mode = self.__role_rules_fallback
        if mode is None:
            self.__execute_without_mode()
        else:
            self.__execute_with_mode(mode)

    @staticmethod
    def __execute_without_mode() -> None:
        BuildCommand().run()

    @staticmethod
    def __execute_with_mode(mode: str) -> None:
        previous_mode = settings.role_rules_fallback
        try:
            settings.role_rules_fallback = mode
            BuildCommand().run()
        finally:
            settings.role_rules_fallback = previous_mode


class InitClient(CliClient):
    def _execute_command(self) -> None:
        InitCommand().run()
