from pathlib import Path

from application import builders
from application.builders.base_config_builder import BaseConfigBuilder
from application.config_sources import ConfigSources
from application.pipelines import PipelineValidationError, PipelineValidator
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
        sources = self.__create_sources(agents_dir)
        builder = self.__create_builder(root_dir, sources)
        try:
            message = builder.build()
        except PipelineValidationError as error:
            print(error)
            raise SystemExit(1) from error
        print(message)

    @staticmethod
    def __create_sources(agents_dir: Path) -> ConfigSources:
        sources = ConfigSources(
            roles=YamlRolesRepository(agents_dir),
            rules=MarkdownRulesRepository(agents_dir),
            ignore=TextIgnoreRepository(agents_dir),
            pipelines=YamlPipelinesRepository(agents_dir),
        )
        return sources

    @staticmethod
    def __create_builder(root_dir: Path, sources: ConfigSources) -> BaseConfigBuilder:
        builder_class = getattr(builders, f"{settings.builder}Builder")
        builder = builder_class(
            root_dir=root_dir,
            sources=sources,
            pipeline_validator=PipelineValidator(),
        )
        return builder


def main() -> None:
    BuildCommand().run()
