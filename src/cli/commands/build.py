from pathlib import Path

from application import builders
from application.builders.base_config_builder import BaseConfigBuilder
from application.interfaces.repositories import (
    IgnoreRepository,
    RolesRepository,
    RulesRepository,
)
from cli.commands.base.agent_config_command import AgentConfigCommand
from infrastructure.repositories import (
    MarkdownRulesRepository,
    TextIgnoreRepository,
    YamlRolesRepository,
)
from infrastructure.settings import settings


class BuildCommand(AgentConfigCommand):
    def __init__(self, role_specific_rules_merge_mode: str | None = None) -> None:
        self.__role_specific_rules_merge_mode = role_specific_rules_merge_mode

    @property
    def name(self) -> str:
        name = "build"
        return name

    @property
    def help_text(self) -> str:
        help_text = "Build native agent configs"
        return help_text

    def _execute_for_agents_dir(self, root_dir: Path, agents_dir: Path) -> None:
        role_specific_rules_merge_mode = self.__resolve_role_specific_rules_merge_mode()
        roles_repository = YamlRolesRepository(agents_dir)
        rules_repository = MarkdownRulesRepository(agents_dir)
        ignore_repository = TextIgnoreRepository(agents_dir)
        builder = self.__create_builder(
            root_dir=root_dir,
            roles_repository=roles_repository,
            rules_repository=rules_repository,
            ignore_repository=ignore_repository,
            role_specific_rules_merge_mode=role_specific_rules_merge_mode,
        )
        message = builder.build()
        print(message)

    def __resolve_role_specific_rules_merge_mode(self) -> str:
        role_specific_rules_merge_mode = self.__role_specific_rules_merge_mode
        if role_specific_rules_merge_mode is None:
            role_specific_rules_merge_mode = settings.role_specific_rules_merge_mode
        return role_specific_rules_merge_mode

    @staticmethod
    def __create_builder(
        root_dir: Path,
        roles_repository: RolesRepository,
        rules_repository: RulesRepository,
        ignore_repository: IgnoreRepository,
        role_specific_rules_merge_mode: str,
    ) -> BaseConfigBuilder:
        builder_class = getattr(builders, f"{settings.builder}Builder")
        builder = builder_class(
            root_dir=root_dir,
            roles_repository=roles_repository,
            rules_repository=rules_repository,
            ignore_repository=ignore_repository,
            role_specific_rules_merge_mode=role_specific_rules_merge_mode,
        )
        return builder


def main() -> None:
    BuildCommand().run()
