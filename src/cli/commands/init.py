from pathlib import Path

from application.config_repositories import TemplateRepositories
from application.initializers import ConfigInitializer
from cli.commands.base.agent_config_command import AgentConfigCommand
from infrastructure.repositories import (
    PackageIgnoreTemplateRepository,
    PackagePipelinesTemplateRepository,
    PackageRolesTemplateRepository,
    PackageRulesTemplateRepository,
)


class InitCommand(AgentConfigCommand):
    def __init__(self) -> None:
        super().__init__()
        self.__repositories: TemplateRepositories
        self.__initializer: ConfigInitializer
        self.__init_repositories()
        self.__init_initializer()

    @property
    def name(self) -> str:
        name = "init"
        return name

    @property
    def help_text(self) -> str:
        help_text = "Initialize agent configs from package templates"
        return help_text

    def __init_repositories(self) -> None:
        repositories = TemplateRepositories(
            roles=PackageRolesTemplateRepository(),
            rules=PackageRulesTemplateRepository(),
            ignore=PackageIgnoreTemplateRepository(),
            pipelines=PackagePipelinesTemplateRepository(),
        )
        self.__repositories = repositories

    def __init_initializer(self) -> None:
        initializer = ConfigInitializer(agents_dir=self._agents_dir, repositories=self.__repositories)
        self.__initializer = initializer

    def _execute_configured(self) -> None:
        created_files, skipped_files = self.__initializer.initialize()
        report = self.__build_report(created_files, skipped_files)
        print(report)

    @staticmethod
    def __build_report(created_files: list[Path], skipped_files: list[Path]) -> str:
        lines: list[str] = []
        if created_files:
            lines.append("Initialized agent configs:")
            lines.extend(f"- {path}" for path in created_files)
        if skipped_files:
            lines.append("Skipped existing agent configs:")
            lines.extend(f"- {path}" for path in skipped_files)
        if not lines:
            lines.append("No agent configs to initialize.")
        report = "\n".join(lines)
        return report


def main() -> None:
    InitCommand().run()
