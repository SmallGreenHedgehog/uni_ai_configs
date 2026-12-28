import contextlib
import io
from abc import ABC, abstractmethod

from cli.commands.build import main as build_main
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

    def run_with_status(self) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                self._execute_command()
            except SystemExit as error:
                exit_code = error.code if isinstance(error.code, int) else int(error.code is not None)
            else:
                exit_code = 0
        result = exit_code, stdout.getvalue(), stderr.getvalue()
        return result

    def _execute_command(self) -> None:
        mode = self.__role_specific_rules_merge_mode
        if mode is None:
            build_main()
        else:
            self.__execute_build_with_mode(mode)

    @staticmethod
    def __execute_build_with_mode(mode: str) -> None:
        previous_mode = settings.role_specific_rules_merge_mode
        settings.role_specific_rules_merge_mode = mode
        try:
            build_main()
        finally:
            settings.role_specific_rules_merge_mode = previous_mode


class InitClient(CliClient):
    def _execute_command(self) -> None:
        InitCommand().run()
