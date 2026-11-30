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
    def __init__(self) -> None:
        super().__init__()
        self.__repositories: ConfigRepositories
        self.__builder: BaseConfigBuilder
        self.__init_repositories()
        self.__init_builder()

    @property
    def name(self) -> str:
        name = "build"
        return name

    @property
    def help_text(self) -> str:
        help_text = "Build native agent configs"
        return help_text

    def __init_repositories(self) -> None:
        roles_repository = YamlRolesRepository(self._agents_dir)
        repositories = ConfigRepositories(
            roles=roles_repository,
            rules=MarkdownRulesRepository(self._agents_dir),
            ignore=TextIgnoreRepository(self._agents_dir),
            pipelines=YamlPipelinesRepository(self._agents_dir, roles_repository),
        )
        self.__repositories = repositories

    def __init_builder(self) -> None:
        builder_class = getattr(builders, f"{settings.builder}Builder")
        builder = builder_class(root_dir=self._root_dir, repositories=self.__repositories)
        self.__builder = builder

    def _execute_configured(self) -> None:
        try:
            message = self.__builder.build()
        except PipelineValidationError as error:
            print(error)
            raise SystemExit(1) from error
        print(message)


def main() -> None:
    BuildCommand().run()
