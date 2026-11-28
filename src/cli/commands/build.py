from pathlib import Path

from application import builders
from application.builders.base_config_builder import BaseConfigBuilder
from application.config_repositories import ConfigRepositories
from application.pipelines import PipelineValidationError
from cli.commands.base.agent_config_command import AgentConfigCommand
from infrastructure.repositories import (
    MarkdownRulesRepository,
    TextIgnoreRepository,
    YamlPipelinesRepository,
    YamlRolesRepository,
)
from infrastructure.settings import settings


class BuildCommand(AgentConfigCommand):
    @property
    def name(self) -> str:
        name = "build"
        return name

    @property
    def help_text(self) -> str:
        help_text = "Build native agent configs"
        return help_text

    def _execute_for_agents_dir(self, root_dir: Path, agents_dir: Path) -> None:
        repositories = self.__create_repositories(agents_dir)
        builder = self.__create_builder(root_dir, repositories)
        try:
            message = builder.build()
        except PipelineValidationError as error:
            print(error)
            raise SystemExit(1) from error
        print(message)

    @staticmethod
    def __create_repositories(agents_dir: Path) -> ConfigRepositories:
        roles_repository = YamlRolesRepository(agents_dir)
        repositories = ConfigRepositories(
            roles=roles_repository,
            rules=MarkdownRulesRepository(agents_dir),
            ignore=TextIgnoreRepository(agents_dir),
            pipelines=YamlPipelinesRepository(agents_dir, roles_repository),
        )
        return repositories

    @staticmethod
    def __create_builder(root_dir: Path, repositories: ConfigRepositories) -> BaseConfigBuilder:
        builder_class = getattr(builders, f"{settings.builder}Builder")
        builder = builder_class(root_dir=root_dir, repositories=repositories)
        return builder


def main() -> None:
    BuildCommand().run()
