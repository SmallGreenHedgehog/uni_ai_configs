from pathlib import Path

from application.build import create_builder_facade
from application.repository_set import RepositorySet
from cli.commands.base.agent_config_command import AgentConfigCommand
from infrastructure.repositories import (
    JsonMCPConfigRepository,
    MarkdownRulesRepository,
    MarkdownSkillsRepository,
    TextIgnoreRepository,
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
        repository_set = RepositorySet(
            roles_repository=YamlRolesRepository(agents_dir),
            rules_repository=MarkdownRulesRepository(agents_dir),
            ignore_repository=TextIgnoreRepository(agents_dir),
            skills_repository=MarkdownSkillsRepository(agents_dir),
            mcp_config_repository=JsonMCPConfigRepository(agents_dir),
        )
        builder = create_builder_facade(
            name=settings.builder,
            root_dir=root_dir,
            repository_set=repository_set,
            role_specific_rules_merge_mode=settings.role_specific_rules_merge_mode,
        )
        message = builder.build()
        print(message)


def main() -> None:
    BuildCommand().run()
